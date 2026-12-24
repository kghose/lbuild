import ldraw.library.colours as col

from lbuild.lib import Chunk


def make_wheel() -> Chunk:
    p = Chunk("wheel")
    wheel_hub = p.add(
        "56908",  # Wheel hub
        col.Light_Grey,
        rot=(0, 180, 0),  # We want to see the inner side ...
    )
    wheel_hub = p.add(
        "61480",  # Tire
        col.Black,
        at=wheel_hub,
        rot=(0, 180, 0),  # We want to see the inner side ...
    )
    return p


def make_wheels() -> Chunk:
    p = Chunk("wheels")
    for n in range(4):
        odd = n % 2
        front = n > 1
        x = 34 if front else 0
        z = -9 if odd else 9
        p.mount(
            make_wheel(),
            rot=(0, 180 * odd, 0),
            technic=(x, 0, z),
        )
    return p


if __name__ == "__main__":
    root = Chunk("test")
    root.mount(make_wheels())
    root.save("test.mpd")
