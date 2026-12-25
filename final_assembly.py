import ldraw.library.colours as col
from ldraw.library.parts import technic

from boxer_engine import make_boxer_engine
from differential import make_differential
from drive_shaft import make_drive_shaft
from lbuild.lib import Assembly

# from rear_suspension import make_rear_suspension
# from front_suspension import make_front_suspension
from rear_frame import make_rear_frame
from wheels import make_wheels


axle_to_axle = 34


if __name__ == "__main__":
    root = Assembly("AWD_model")
    rear_wheels = root.mount(make_wheels())
    # front_wheels = root.mount(make_wheels(), technic=(axle_to_axle, 0, 0))

    rear_frame = root.mount(make_rear_frame(), at=rear_wheels)
    # front_differential = root.mount(
    #     make_differential(), rot=(0, 180, 0), technic=(axle_to_axle, 0, 0)
    # )
    #
    # drive_shaft = root.mount(
    #     make_drive_shaft(),
    #     at=rear_frame,
    #     technic=(3, 0, 0),
    # )
    # # rear_suspension = root.mount(make_rear_suspension(), at=rear_body)
    # engine = root.mount(
    #     make_boxer_engine(),
    #     at=rear_frame,
    #     rot=(0, 90, 0),
    #     technic=(axle_to_axle + 4, -5, 0),
    # )

    root.save("test.mpd")
