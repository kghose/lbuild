from dataclasses import dataclass, field
from pathlib import Path
from ldraw import Identity, Matrix, Model, Piece, Vector, XAxis, YAxis, ZAxis

STUD = 20  # 1 Technic stud / pinhole pitch in LDU
PLATE = 8  # 1 plate height in LDU (-Y is up)

type Vec3 = tuple[float, float, float]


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


def euler(x: float = 0, y: float = 0, z: float = 0) -> Matrix:
    m = Identity()
    if x:
        m = m.rotate(x, XAxis)
    if y:
        m = m.rotate(y, YAxis)
    if z:
        m = m.rotate(z, ZAxis)
    return m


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
    ) -> "Frame":
        delta = _resolve_ldu(ldu=ldu, grid=grid, technic=technic)
        world_pos = self.pos + (self.rot * Vector(*delta))
        world_rot = self.rot * euler(*rot)
        return Frame(world_pos, world_rot)


class Chunk:
    def __init__(self, name: str, origin: Frame | None = None):
        self.model = Model(name=name)
        self.origin = origin or Frame()

    def add(
        self,
        part: str,
        colour: int | str,
        at: Frame | None = None,
        *,
        ldu: Vec3 = (0, 0, 0),
        grid: Vec3 = (0, 0, 0),
        technic: Vec3 = (0, 0, 0),
        rot: Vec3 = (0, 0, 0),
    ) -> Frame:
        frame = (at or self.origin).offset(
            ldu=ldu, grid=grid, technic=technic, rot=rot
        )
        self.model.add(
            Piece.place(part, colour=colour, position=frame.pos, matrix=frame.rot)
        )
        return frame

    def mount(
        self,
        child: "Chunk",
        at: Frame | None = None,
        *,
        ldu: Vec3 = (0, 0, 0),
        grid: Vec3 = (0, 0, 0),
        technic: Vec3 = (0, 0, 0),
        rot: Vec3 = (0, 0, 0),
    ) -> Frame:
        base = (at or self.origin).offset(
            ldu=ldu, grid=grid, technic=technic, rot=rot
        )
        for item in child.model.objects:
            if isinstance(item, Piece):
                moved = base.offset(
                    ldu=(item.position.x, item.position.y, item.position.z)
                )
                self.model.add(
                    Piece.place(
                        item.part,
                        colour=item.colour,
                        position=moved.pos,
                        matrix=base.rot * item.matrix,
                    )
                )
        return base

    def save(self, path: str | Path) -> None:
        self.model.save(Path(path))

