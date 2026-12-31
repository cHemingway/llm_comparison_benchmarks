"""What a STEP file holds, and the box around it. The box needs cadquery-ocp-novtk (Open CASCADE), which is only loaded when a file is measured."""

import re
from pathlib import Path


def names(path: Path) -> set[str]:
    """Every text in it. Board editors name each part by its reference, so a part whose reference isn't here may have no 3D model."""
    return set(re.findall(r"'([^']*)'", path.read_text(encoding="utf-8", errors="replace")))


def bounding_box(path: Path) -> tuple[float, float, float]:
    """Its size along x, y and z, in mm. ValueError if there is nothing in it that can be measured."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader

    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError(f"{path.name} can't be read")
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(reader.OneShape(), box, False, False)  # the faces themselves, without the margin for tolerances
    if box.IsVoid():
        raise ValueError(f"{path.name} has no shapes in it")
    low, high = box.CornerMin(), box.CornerMax()
    return high.X() - low.X(), high.Y() - low.Y(), high.Z() - low.Z()
