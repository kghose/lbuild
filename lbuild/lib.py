from dataclasses import dataclass, field
from pathlib import Path

from ldraw import Identity, Matrix, Piece, Vector, XAxis, YAxis, ZAxis
from ldraw.library.colours import Colour

STUD = 20  # 1 Technic stud / pinhole pitch in LDU
PLATE = 8  # 1 plate height in LDU (-Y is up)

type Vec3 = tuple[float, float, float]
type Axis = type[XAxis | YAxis | ZAxis]


def D(x: float = 0, y: float = 0, z: float = 0) -> Vec3:
    """System grid: x, z in studs (20 LDU), y in plates (8 LDU)."""
    return (x * STUD, y * PLATE, z * STUD)


def T(x: float = 0, y: float = 0, z: float = 0) -> Vec3:
    """Technic cubic grid: x, y, z all in studs (20 LDU)."""
    return (x * STUD, y * STUD, z * STUD)


def _resolve_ldu(
    ldu: Vec3 = (0, 0, 0),
    grid: Vec3 = (0, 0, 0),
    technic: Vec3 = (0, 0, 0),
) -> Vec3:
    dx, dy, dz = D(*grid)
    tx, ty, tz = T(*technic)
    return (ldu[0] + dx + tx, ldu[1] + dy + ty, ldu[2] + dz + tz)


from math import atan2, degrees, hypot
# from ldraw import Identity, Vector, XAxis, YAxis, ZAxis


def _axis_unit(axis: Axis) -> tuple[float, float, float]:
    if axis is XAxis:
        return (1.0, 0.0, 0.0)
    if axis is YAxis:
        return (0.0, 1.0, 0.0)
    return (0.0, 0.0, 1.0)


def _to_tuple(v: Vector) -> tuple[float, float, float]:
    return (float(v.x), float(v.y), float(v.z))


def _dot(
    a: tuple[float, float, float],
    b: tuple[float, float, float],
) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(
    a: tuple[float, float, float],
    b: tuple[float, float, float],
) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def solve_two_point(
    ref1: Frame,
    ref2: Frame,
    *,
    piece_p1: Vec3 = (0, 0, 0),
    piece_p2: Vec3,
    ref1_p: Vec3 = (0, 0, 0),
    ref2_p: Vec3 = (0, 0, 0),
    axis: Axis = YAxis,
    axis_in_ref1: bool = True,
    pre_rot: Vec3 = (0, 0, 0),
    unit: str = "technic",
    eps: float = 1e-9,
) -> Frame:
    """Pin piece_p1 -> ref1(ref1_p) and minimize distance from piece_p2 -> ref2(ref2_p)."""
    scale_fn = (
        (lambda p: T(*p))
        if unit == "technic"
        else (lambda p: D(*p))
        if unit == "grid"
        else (lambda p: p)
    )
    p1 = Vector(*scale_fn(piece_p1))
    p2 = Vector(*scale_fn(piece_p2))

    # Bring each target point into the shared enclosing Chunk space.
    q1 = ref1.pos + (ref1.rot * Vector(*scale_fn(ref1_p)))
    q2 = ref2.pos + (ref2.rot * Vector(*scale_fn(ref2_p)))

    base_rot = ref1.rot if axis_in_ref1 else Identity()
    base_inv = base_rot.transpose()

    r0 = rae(*pre_rot)
    v = _to_tuple(base_inv * (r0 * (p2 - p1)))
    w = _to_tuple(base_inv * (q2 - q1))
    u = _axis_unit(axis)

    a = _dot(v, w) - _dot(u, v) * _dot(u, w)
    b = _dot(u, _cross(v, w))
    theta = degrees(atan2(b, a)) if hypot(a, b) > eps else 0.0

    v_vec = Vector(*v)
    w_vec = Vector(*w)

    def _err_sq(angle: float) -> float:
        d = _to_tuple((_axis_rot(angle, axis) * v_vec) - w_vec)
        return _dot(d, d)

    best_theta = theta if _err_sq(theta) <= _err_sq(-theta) else -theta

    rot = base_rot * _axis_rot(best_theta, axis) * base_inv * r0
    pos = q1 - (rot * p1)
    return Frame(pos, rot)



def _axis_rot(angle: float, axis: Axis) -> Matrix:
    return Identity().rotate(angle, axis) if angle else Identity()


def rae(
    roll: float = 0,
    azimuth: float = 0,
    elevation: float = 0,
    *,
    roll_axis: Axis = ZAxis,
) -> Matrix:
    """Roll around `roll_axis`, pitch by `elevation` (Z), then turn `azimuth` (Y)."""
    r_roll = _axis_rot(roll, roll_axis)
    r_el = _axis_rot(elevation, XAxis)
    r_az = _axis_rot(azimuth, YAxis)
    return r_az * r_el * r_roll


def _submodel_name(name: str) -> str:
    return name if name.endswith(".ldr") else f"{name}.ldr"


def _piece_line(part: str, colour: int | Colour, frame: Frame) -> str:
    piece = Piece.place(
        part,
        colour=colour,
        position=frame.pos,
        matrix=frame.rot,
    )
    return str(piece).strip()


@dataclass(frozen=True)
class Frame:
    pos: Vector = field(default_factory=lambda: Vector(0, 0, 0))
    rot: Matrix = field(default_factory=Identity)

    def offset(
        self,
        ldu: Vec3 = (0, 0, 0),
        rot: Vec3 = (0, 0, 0),
        *,
        grid: Vec3 = (0, 0, 0),
        technic: Vec3 = (0, 0, 0),
    ) -> Frame:
        delta = _resolve_ldu(ldu=ldu, grid=grid, technic=technic)
        world_pos = self.pos + (self.rot * Vector(*delta))
        world_rot = self.rot * rae(*rot)
        return Frame(world_pos, world_rot)

    def compose(self, local: Frame) -> Frame:
        return Frame(
            pos=self.pos + (self.rot * local.pos),
            rot=self.rot * local.rot,
        )


@dataclass(frozen=True)
class _PartEntry:
    part: str
    colour: int | Colour
    frame: Frame


@dataclass(frozen=True)
class _MountEntry:
    child: Chunk
    frame: Frame


@dataclass(frozen=True)
class _StepEntry:
    pass


type _Entry = _PartEntry | _MountEntry | _StepEntry


# TODO: Flag spaces in model names
# TODO: Add case-insensitive duplicate name check


class Chunk:
    def __init__(self, name: str, origin: Frame | None = None):
        self.name: str = name
        self.origin: Frame = origin or Frame()
        self.entries: list[_Entry] = []

    def add(
        self,
        part: str,
        colour: int | Colour,
        at: Frame | None = None,
        *,
        ldu: Vec3 = (0, 0, 0),
        grid: Vec3 = (0, 0, 0),
        technic: Vec3 = (0, 0, 0),
        rot: Vec3 = (0, 0, 0),
    ) -> Frame:
        frame = (at or self.origin).offset(ldu=ldu, grid=grid, technic=technic, rot=rot)
        self.entries.append(_PartEntry(part, colour, frame))
        return frame

    def mount(
        self,
        child: Chunk,
        at: Frame | None = None,
        *,
        ldu: Vec3 = (0, 0, 0),
        grid: Vec3 = (0, 0, 0),
        technic: Vec3 = (0, 0, 0),
        rot: Vec3 = (0, 0, 0),
    ) -> Frame:
        base = (at or self.origin).offset(ldu=ldu, grid=grid, technic=technic, rot=rot)
        self.entries.append(_MountEntry(child, base))
        return base

    def step(self) -> None:
        """Emit an LDraw `0 STEP` instruction break at this point."""
        if self.entries and not isinstance(self.entries[-1], _StepEntry):
            self.entries.append(_StepEntry())

    def _flatten_lines(self, base: Frame) -> list[str]:
        lines: list[str] = []
        for entry in self.entries:
            match entry:
                case _PartEntry(part, colour, frame):
                    lines.append(_piece_line(part, colour, base.compose(frame)))
                case _MountEntry(child, mount_frame):
                    lines.extend(child._flatten_lines(base.compose(mount_frame)))
                case _StepEntry():
                    if lines and lines[-1] != "0 STEP":
                        lines.append("0 STEP")
        return lines

    def _to_mpd_lines(self) -> list[str]:
        fname = _submodel_name(self.name)
        lines = [f"0 Name: {fname}"]
        for entry in self.entries:
            match entry:
                case _PartEntry(part, colour, frame):
                    lines.append(_piece_line(part, colour, frame))
                case _MountEntry(child, frame):
                    lines.append(_piece_line(_submodel_name(child.name), 16, frame))
                case _StepEntry():
                    lines.append("0 STEP")
        return lines

    def _save_mpd(self, target: Path) -> None:
        ordered: list[Chunk] = []
        seen: set[str] = set()

        def visit(chunk: Chunk) -> None:
            key = _submodel_name(chunk.name)
            if key in seen:
                return
            seen.add(key)
            ordered.append(chunk)
            for entry in chunk.entries:
                if isinstance(entry, _MountEntry):
                    visit(entry.child)

        visit(self)

        blocks: list[str] = []
        for chunk in ordered:
            fname = _submodel_name(chunk.name)
            blocks.append(f"0 FILE {fname}")
            blocks.extend(chunk._to_mpd_lines())
            blocks.append("0 NOFILE")
            blocks.append("")

        target.write_text("\n".join(blocks), encoding="utf-8")

    def save(self, path: str | Path) -> None:
        target = Path(path)
        if target.suffix.lower() == ".mpd":
            self._save_mpd(target)
            return

        header = [f"0 Name: {_submodel_name(self.name)}"]
        body = self._flatten_lines(Frame())
        target.write_text("\n".join(header + body) + "\n", encoding="utf-8")
