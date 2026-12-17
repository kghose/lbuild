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
