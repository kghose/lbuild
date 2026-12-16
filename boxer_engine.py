import ldraw.library.colours as col
from ldraw.library.parts import technic
from lbuild.lib import Chunk, Frame

from boxer_crankshaft import make_crankshaft


def make_engine() -> Chunk:
    p = Chunk("engine")
    cs = p.mount(make_crankshaft())

    t1 = p.add(
        technic.TechnicBeam3X3T_Shaped,
        col.Red,
        at=cs,
        rot=(0, 0, 90),
        technic=(0.5, 0, 0),
    )
    p1 = p.add(
        technic.TechnicPinLongWithFrictionType2,
        col.Blue,
        at=t1,
        rot=(0, 0, 90),
        technic=(1, 0, 2),
    )
    p2 = p.add(
        technic.TechnicPinLongWithFrictionType2,
        col.Blue,
        at=t1,
        rot=(0, 0, 90),
        technic=(-1, 0, 2),
    )

    mid_support = p.add(
        technic.TechnicCrossBlock1X3_Axle_Pin_Axle_,
        col.Black,
        rot=(0, 90, 0),
        technic=(5, 0, 0),
    )
    cross_support1 = p.add(
        technic.TechnicAxle3,
        col.Light_Grey,
        rot=(0, 0, 0),
        at=mid_support,
        technic=(0, 1, 0),
    )
    c1 = p.add(
        "42135",
        col.Yellow,
        rot=(0, 90, 0),
        at=cross_support1,
        technic=(-1, 0, 0),
    )


    cross_support2 = p.add(
        technic.TechnicAxle3,
        col.Light_Grey,
        rot=(0, 0, 0),
        at=mid_support,
        technic=(0, -1, 0),
    )



    # b1 = p.add(
    #     technic.TechnicAxle11,
    #     col.Black,
    #     rot=(0, 0, 0),
    #     technic=(4, -1.5, -2.2),
    # )
    #
    # b2 = p.add(
    #     technic.TechnicAxle11,
    #     col.Black,
    #     rot=(0, 0, 0),
    #     technic=(4, -1.5, 2.2),
    # )

    h1 = p.add(
        technic.TechnicEngineCylinderHeadWithSideSlots,
        col.Trans_Clear,
        at=p1,
        rot=(90, 90, 180),
        # technic=(2, 0, 3.2),
        technic=(-1.5, 1, 1.25),
    )
    h2 = p.add(
        technic.TechnicEngineCylinderHeadWithSideSlots,
        col.Trans_Clear,
        rot=(90, 90, 0),
        technic=(3.5, 0, -3.2),
    )
    h3 = p.add(
        technic.TechnicEngineCylinderHeadWithSideSlots,
        col.Trans_Clear,
        rot=(90, 90, 180),
        technic=(6.5, 0, 3.5),
    )
    h4 = p.add(
        technic.TechnicEngineCylinderHeadWithSideSlots,
        col.Trans_Clear,
        rot=(90, 90, 0),
        technic=(8, 0, -3.5),
    )

    return p


if __name__ == "__main__":
    root = Chunk("boxer.ldr")
    root.mount(make_engine())
    root.save("test.mpd")
