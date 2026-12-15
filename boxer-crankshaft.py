import ldraw.library.colours as col
from ldraw.library.parts import technic
from lbuild.lib import Chunk, Frame


def make_piston() -> Chunk:
    p = Chunk("piston")
    rod = p.add(
        technic.TechnicEngineConnectingRod,
        col.Light_Grey,
        rot=(0, 0, -90),
    )
    p.add(
        technic.TechnicEnginePistonRound,
        col.Yellow,
        at=rod,
        technic=(0, -2, 0),
        rot=(0, 90, 0),
    )
    return p


def make_crankshaft() -> Chunk:
    c = Chunk("crankshaft")
    piston = make_piston()

    a1 = c.add(
        technic.TechnicAxle3,
        col.Red,
    )

    c1 = c.add(
        technic.TechnicEngineCrankshaftWithHoleAndBlocker,
        col.Yellow,
        at=a1,
        rot=(0, 90, 0),
        technic=(2, 0, 0),
    )
    c.mount(
        piston,
        at=c1,
        technic=(-0.5, 0, 0),
    )
    plate1 = c.add(
        "41677",
        col.Light_Grey,
        at=c1,
        rot=(90, 90, 0),
        technic=(-0.5, 0, 0.75),
    )

    c2 = c.add(
        technic.TechnicEngineCrankshaftWithHoleAndBlocker,
        col.Yellow,
        at=plate1,
        rot=(90, 0, -90),
        technic=(0, 0.75, 0.5),
    )
    c.mount(
        piston,
        at=c2,
        technic=(-0.5, 0, 0),
    )
    spacer = c.add(
        technic.TechnicAxle2,
        col.Red,
        at=c2,
        rot=(0, 90, 0),
        technic=(0, 0, -1.5),
    )

    c3 = c.add(
        technic.TechnicEngineCrankshaftWithHoleAndBlocker,
        col.Yellow,
        at=spacer,
        rot=(180, 90, 0),
        technic=(1.5, 0, 0),
    )
    c.mount(
        piston,
        at=c3,
        rot=(0, 0, 180),
        technic=(-0.5, 0, 0),
    )
    plate2 = c.add(
        "41677",
        col.Light_Grey,
        at=c3,
        rot=(90, 90, 0),
        technic=(-0.5, 0, 0.75),
    )

    c4 = c.add(
        technic.TechnicEngineCrankshaftWithHoleAndBlocker,
        col.Yellow,
        at=plate2,
        rot=(90, 0, -90),
        technic=(0, 0.75, 0.5),
    )
    c.mount(
        piston,
        at=c4,
        rot=(0, 0, 180),
        technic=(-0.5, 0, 0),
    )

    c.add(
        technic.TechnicAxle3,
        col.Red,
        at=c4,
        rot=(0, 90, 0),
        technic=(0, 0, -2),
    )

    return c


def make_engine_block() -> Chunk:
    eng = Chunk("engine_block")
    # t1 = eng.add(technic.TechnicBeam3X3T_Shaped, col.Red)
    # eng.mount(make_crankshaft(), at=t1, technic=(0, 0, 1))
    eng.mount(make_crankshaft())
    return eng


if __name__ == "__main__":
    root = Chunk("boxer.ldr")
    root.mount(make_engine_block())
    root.save("boxer.ldr")
