import ldraw.library.colours as col

from lbuild.lib import Assembly


def make_wheel() -> Assembly:
    p = Assembly("wheel")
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


def make_wheels() -> Assembly:
    p = Assembly("wheels")
    for side in [-1, 1]:
        p.mount(
            make_wheel(),
            rot=(0, 90 + side * -90, 0),
            technic=(0, 0, 9 * side),
        )
    return p


if __name__ == "__main__":
    root = Assembly("test")
    root.mount(make_wheels())
    root.save("test.mpd")
