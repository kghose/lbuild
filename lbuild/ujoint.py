"""Construct a u-joint model."""

import ldraw.library.colours as col
from ldraw.colour import Colour
from ldraw.library.parts import technic

from lbuild.lib import Assembly


def make_u_joint(
    rot: float = 0,
    bend: float = 0,
    color: Colour = col.Light_Grey,
) -> Assembly:
    p = Assembly(f"ujoint_{rot}_{bend}")
    input = p.add(
        technic.TechnicUniversalJoint3LEnd,
        color,
        rot=(rot, 0, 0),
    )
    centre = p.add(
        technic.TechnicUniversalJoint3LCentre,
        color,
        at=input,
        rot=(0, 0, bend),
    )
    output = p.add(
        technic.TechnicUniversalJoint3LEnd, color, at=centre, rot=(90, 0, 180)
    )

    return p


if __name__ == "__main__":
    root = Assembly("test")
    root.mount(make_u_joint(0, 45))
    root.mount(make_u_joint(-45, 45), technic=(2, 0, 0))
    root.save("test.mpd")
