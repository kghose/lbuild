import ldraw.library.colours as col
from ldraw.library.parts import technic

from boxer_crankshaft import make_crankshaft
from lbuild.lib import Chunk


def make_engine_base() -> Chunk:
    p = Chunk("engine_base")
    for n in [0, 1, 2, 3]:
        odd = n % 2
        p.add(
            # technic.TechnicCrossBlock3X2_Axle_TriplePin_,
            technic.TechnicBeam2X4LiftarmBent90,
            col.Dark_Grey,
            rot=(0, 180 * odd, -90),
            technic=(((-1) ** odd) * -2 + 2, -1, 2.25 * n - odd * 3.75 + 1.5),
        )
        if odd:
            p.add(
                technic.TechnicBeam5X0_5,
                col.Dark_Grey,
                rot=(90, 90, 0),
                technic=(2, 2, 2.25 * n - 1.5),
            )

    p.add(
        technic.TechnicBeam3X3T_Shaped,
        col.Dark_Grey,
        rot=(90, -90, 0),
        technic=(2, 0, -1.5),
    )
    p.add(
        technic.TechnicBeam3X3T_Shaped,
        col.Dark_Grey,
        rot=(90, 90, 0),
        technic=(2, 0, 7.5),
    )

    return p


def make_cylinder_heads() -> Chunk:
    p = Chunk("cylinder_heads")
    for n in [0, 1, 2, 3]:
        odd = n % 2
        p.add(
            technic.TechnicEngineCylinderHeadWithSideSlots,
            col.Trans_Clear,
            rot=(-90 + odd * 180, 0, 0),
            technic=(((-1) ** odd) * -3.25 + 2, 0, 2.25 * n - odd * 0.75),
        )
    return p


def make_boxer_engine() -> Chunk:
    p = Chunk("engine")
    base = p.mount(make_engine_base())
    p.mount(
        make_crankshaft(),
        at=base,
        technic=(2, 0, 0),
    )
    p.mount(
        make_cylinder_heads(),
        at=base,
        technic=(0, 0, 0),
    )
    return p


if __name__ == "__main__":
    root = Chunk("boxer.ldr")
    root.mount(make_boxer_engine())
    root.save("test.mpd")
