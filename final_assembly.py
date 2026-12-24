import ldraw.library.colours as col
from ldraw.library.parts import technic

from boxer_engine import make_boxer_engine
from lbuild.lib import Chunk
from rear_body import make_rear_body
from rear_suspension import make_rear_suspension
from wheels import make_wheels

if __name__ == "__main__":
    root = Chunk("test")
    wheels = root.mount(make_wheels()) 
    rear_body = root.mount(make_rear_body())
    rear_suspension = root.mount(make_rear_suspension(), at=rear_body)
    engine = root.mount(
        make_boxer_engine(),
        at=wheels,
        rot=(0, 90, 0),
        technic=(40, -5, 0),
    )

    root.save("test.mpd")
