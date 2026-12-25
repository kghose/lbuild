import ldraw.library.colours as col
from ldraw.library.parts import technic
from lbuild.lib import Assembly, Frame


def make_piston() -> Assembly:
    p = Assembly("piston")
    rod = p.add(
        technic.TechnicEngineConnectingRod,
        col.Light_Grey,
    )
    p.add(
        technic.TechnicEnginePistonRound,
        col.Yellow,
        at=rod,
        technic=(0, -2, 0),
    )
    return p


def make_crankshaft() -> Assembly:
    c = Assembly("crankshaft")
    piston = make_piston()

    c1 = c.add(
        technic.TechnicEngineCrankshaftWithHoleAndBlocker,
        col.Yellow,
    )
    c.mount(
        piston,
        at=c1,
        rot=(-90, 0, 0),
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
        rot=(0, 90, 90),
        technic=(0, 0.75, 0.5),
    )
    c.mount(
        piston,
        at=c2,
        rot=(-90, 0, 0),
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
        rot=(90, 0, 0),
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
        rot=(-90, 0, 90),
        technic=(0, 0.75, 0.5),
    )
    c.mount(
        piston,
        at=c4,
        rot=(90, 0, 0),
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


if __name__ == "__main__":
    root = Assembly("boxer.ldr")
    root.mount(make_crankshaft())
    root.save("test.mpd")
