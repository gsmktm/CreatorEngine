"""Shared perspective camera. Positive Z points away, positions use world units."""
from dataclasses import dataclass
from math import cos, sin, radians, tan


def slide(t, start=0., stop=1., ease=True):
    x = max(0., min(1., (t-start)/(stop-start)))
    return x*x*(3-2*x) if ease else x


@dataclass(frozen=True)
class Camera:
    width: int
    height: int
    x: float = 0.
    y: float = 0.
    z: float = 0.
    roll: float = 0.
    fov: float = 40.

    def project(self, x, y, z, radius=0.):
        if z <= self.z or not 0 < self.fov < 180:
            raise ValueError("Check near plane and field of view")
        scale = min(self.width,self.height)/(2*tan(radians(self.fov/2))*(z-self.z))
        c, s = cos(self.roll), sin(self.roll)
        dx, dy = x-self.x, y-self.y
        return (self.width*.5+scale*(c*dx-s*dy),
                self.height*.5+scale*(s*dx+c*dy), scale*radius)
