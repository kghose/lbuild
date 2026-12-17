import ldraw.library.colours as col
from ldraw.library.parts import technic

from boxer_crankshaft import make_crankshaft
from lbuild.lib import Chunk


def make_cross_beam() -> Chunk:
    p = Chunk("cross-strut")

    vertical = p.add(
        technic.TechnicCrossBlock1X3_Axle_Pin_Axle_,
        col.Black,
        rot=(0, 90, 0),
        technic=(5, 0, 0),
    )

    cross = [
        p.add(
            technic.TechnicAxle3,
            col.Light_Grey,
            rot=(0, 0, 0),
            at=vertical,
            technic=(0, y, 0),
        )
        for y in [1, -1]
    ]

    for x, y, r, c in [(-1, 0, 90, 0), (1, 0, -90, 0), (-1, 0, 90, 1), (1, 0, -90, 1)]:
        p.add(
            "42135",
            col.Yellow,
            rot=(0, r, 0),
            at=cross[c],
            technic=(x, y, 0),
        )

    return p


def make_engine() -> Chunk:
    p = Chunk("engine")

    cross_beam = [p.mount(make_cross_beam(), technic=(x, 0, 0)) for x in [0, 4.5, 9]]

    axial_beam = [
        p.add(
            technic.TechnicAxle12,
            col.Light_Grey,
            rot=(0, 0, 0),
            at=cross_beam[2],
            technic=(0, y, z),
        )
        for y in [1, -1]
        for z in [2, -2]
    ]

    cs = p.mount(
        make_crankshaft(),
        at=cross_beam[0],
        technic=(4.5, 0, 0),
    )
    p.add(
            technic.TechnicGear14ToothBevel,
            col.Light_Grey,
            at=cs,
            rot=(0, 90, 0),
            technic=(-0.5, 0, 0)
            )

    ph_z = 3.25
    for cb  in [0, 1]:
        p.add(
            technic.TechnicEngineCylinderHeadWithSideSlots,
            col.Trans_Clear,
            at=cross_beam[cb],
            rot=(-90, 90, 0),
            technic=(6.5, 0, ph_z),
        )
    for cb  in [1, 2]:
        p.add(
            technic.TechnicEngineCylinderHeadWithSideSlots,
            col.Trans_Clear,
            at=cross_beam[cb],
            rot=(90, 90, 0),
            technic=(3.5, 0, -ph_z),
        )


    return p


if __name__ == "__main__":
    root = Chunk("boxer.ldr")
    root.mount(make_engine())
    root.save("test.mpd")
