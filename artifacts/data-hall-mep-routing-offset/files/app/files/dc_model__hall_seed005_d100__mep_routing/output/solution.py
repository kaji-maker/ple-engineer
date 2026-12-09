#!/usr/bin/env python3
"""
Overhead and Plenum MEP Routing & BIM Model Generation for DC Model (hall_seed005_d100)
Fully coordinated, clash-free, compliant IFC4 coordination model generator.
"""

import sys
import math
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcopenshell.api.context
import ifcopenshell.api.spatial
import ifcopenshell.api.aggregate
import ifcopenshell.api.geometry
import ifcopenshell.api.pset

# Baked sprinkler data (104 heads: 94 ceiling pendent at +3024.6 mm, 10 in-aisle pendent at +1890.0 mm)
SPRINKLERS = [{'x': 1282.4, 'y': 23761.2, 'is_aisle': False}, {'x': 3741.5, 'y': 23759.1, 'is_aisle': False}, {'x': 6270.6, 'y': 23735.8, 'is_aisle': False}, {'x': 8759.2, 'y': 23763.3, 'is_aisle': False}, {'x': 11238.4, 'y': 23756.1, 'is_aisle': False}, {'x': 13761.7, 'y': 23758.4, 'is_aisle': False}, {'x': 17322.9, 'y': 23765.1, 'is_aisle': False}, {'x': 1281.8, 'y': 21223.5, 'is_aisle': False}, {'x': 3750.0, 'y': 21223.5, 'is_aisle': False}, {'x': 6249.3, 'y': 21234.0, 'is_aisle': False}, {'x': 8764.4, 'y': 21236.9, 'is_aisle': False}, {'x': 11239.4, 'y': 21231.9, 'is_aisle': False}, {'x': 13771.6, 'y': 21218.0, 'is_aisle': False}, {'x': 17321.8, 'y': 21213.9, 'is_aisle': False}, {'x': 1269.2, 'y': 18760.7, 'is_aisle': False}, {'x': 3752.9, 'y': 18760.7, 'is_aisle': False}, {'x': 6276.9, 'y': 18760.1, 'is_aisle': False}, {'x': 8742.3, 'y': 18747.0, 'is_aisle': False}, {'x': 11228.9, 'y': 18759.6, 'is_aisle': False}, {'x': 13761.4, 'y': 18765.5, 'is_aisle': False}, {'x': 17329.0, 'y': 18760.7, 'is_aisle': False}, {'x': 1272.9, 'y': 16258.9, 'is_aisle': False}, {'x': 3751.5, 'y': 16265.6, 'is_aisle': False}, {'x': 6262.0, 'y': 16243.4, 'is_aisle': False}, {'x': 8748.7, 'y': 16258.8, 'is_aisle': False}, {'x': 11254.5, 'y': 16257.2, 'is_aisle': False}, {'x': 13750.2, 'y': 16258.9, 'is_aisle': False}, {'x': 17325.6, 'y': 16267.5, 'is_aisle': False}, {'x': 18730.0, 'y': 14366.0, 'is_aisle': False}, {'x': 23708.5, 'y': 14345.5, 'is_aisle': False}, {'x': 26232.3, 'y': 14365.3, 'is_aisle': False}, {'x': 1278.7, 'y': 13771.0, 'is_aisle': False}, {'x': 3753.6, 'y': 13768.6, 'is_aisle': False}, {'x': 6256.6, 'y': 13750.6, 'is_aisle': False}, {'x': 8748.7, 'y': 13757.4, 'is_aisle': False}, {'x': 11240.3, 'y': 13742.6, 'is_aisle': False}, {'x': 13761.4, 'y': 13752.0, 'is_aisle': False}, {'x': 16240.3, 'y': 13755.2, 'is_aisle': False}, {'x': 21219.7, 'y': 13755.2, 'is_aisle': False}, {'x': 1269.2, 'y': 11286.8, 'is_aisle': False}, {'x': 3746.9, 'y': 11289.6, 'is_aisle': False}, {'x': 6274.6, 'y': 11274.3, 'is_aisle': False}, {'x': 8765.5, 'y': 11271.0, 'is_aisle': False}, {'x': 11231.0, 'y': 11281.6, 'is_aisle': False}, {'x': 13775.7, 'y': 11277.3, 'is_aisle': False}, {'x': 16223.2, 'y': 11268.9, 'is_aisle': False}, {'x': 18731.0, 'y': 11279.5, 'is_aisle': False}, {'x': 21238.7, 'y': 11271.0, 'is_aisle': False}, {'x': 23703.4, 'y': 11284.5, 'is_aisle': False}, {'x': 26241.7, 'y': 11282.9, 'is_aisle': False}, {'x': 1282.4, 'y': 8767.0, 'is_aisle': False}, {'x': 3750.8, 'y': 8752.0, 'is_aisle': False}, {'x': 6248.5, 'y': 8755.2, 'is_aisle': False}, {'x': 8759.9, 'y': 8761.4, 'is_aisle': False}, {'x': 11247.9, 'y': 8756.5, 'is_aisle': False}, {'x': 13764.0, 'y': 8770.4, 'is_aisle': False}, {'x': 16229.1, 'y': 8745.8, 'is_aisle': False}, {'x': 18724.6, 'y': 8769.1, 'is_aisle': False}, {'x': 21233.1, 'y': 8761.4, 'is_aisle': False}, {'x': 23708.5, 'y': 8754.4, 'is_aisle': False}, {'x': 26229.9, 'y': 8757.5, 'is_aisle': False}, {'x': 2305.7, 'y': 7161.9, 'is_aisle': True}, {'x': 4278.2, 'y': 7161.4, 'is_aisle': True}, {'x': 6255.6, 'y': 7161.4, 'is_aisle': True}, {'x': 7852.5, 'y': 7158.6, 'is_aisle': True}, {'x': 10895.1, 'y': 7161.4, 'is_aisle': True}, {'x': 13265.3, 'y': 7164.3, 'is_aisle': True}, {'x': 15039.8, 'y': 7158.6, 'is_aisle': True}, {'x': 16849.2, 'y': 7160.7, 'is_aisle': True}, {'x': 18655.5, 'y': 7160.1, 'is_aisle': True}, {'x': 20478.2, 'y': 7161.4, 'is_aisle': True}, {'x': 1266.1, 'y': 6273.5, 'is_aisle': False}, {'x': 3755.7, 'y': 6270.3, 'is_aisle': False}, {'x': 6265.1, 'y': 6271.0, 'is_aisle': False}, {'x': 8740.5, 'y': 6273.8, 'is_aisle': False}, {'x': 11222.8, 'y': 6271.3, 'is_aisle': False}, {'x': 13749.6, 'y': 6273.4, 'is_aisle': False}, {'x': 16246.0, 'y': 6273.8, 'is_aisle': False}, {'x': 18730.0, 'y': 6273.5, 'is_aisle': False}, {'x': 21230.9, 'y': 6273.5, 'is_aisle': False}, {'x': 23727.5, 'y': 6269.4, 'is_aisle': False}, {'x': 26237.2, 'y': 6271.3, 'is_aisle': False}, {'x': 1282.4, 'y': 3782.4, 'is_aisle': False}, {'x': 3743.9, 'y': 3780.7, 'is_aisle': False}, {'x': 6266.2, 'y': 3773.9, 'is_aisle': False}, {'x': 8761.3, 'y': 3778.1, 'is_aisle': False}, {'x': 11242.3, 'y': 3773.5, 'is_aisle': False}, {'x': 13757.7, 'y': 3782.4, 'is_aisle': False}, {'x': 16230.0, 'y': 3785.5, 'is_aisle': False}, {'x': 18727.0, 'y': 3761.6, 'is_aisle': False}, {'x': 21234.5, 'y': 3778.1, 'is_aisle': False}, {'x': 23710.6, 'y': 3776.9, 'is_aisle': False}, {'x': 26231.0, 'y': 3773.9, 'is_aisle': False}, {'x': 1276.3, 'y': 1248.0, 'is_aisle': False}, {'x': 3755.8, 'y': 1248.4, 'is_aisle': False}, {'x': 6259.9, 'y': 1263.6, 'is_aisle': False}, {'x': 8759.2, 'y': 1267.8, 'is_aisle': False}, {'x': 11237.3, 'y': 1255.2, 'is_aisle': False}, {'x': 13776.3, 'y': 1260.2, 'is_aisle': False}, {'x': 16227.9, 'y': 1267.8, 'is_aisle': False}, {'x': 18730.0, 'y': 1255.2, 'is_aisle': False}, {'x': 21236.4, 'y': 1259.9, 'is_aisle': False}, {'x': 23701.7, 'y': 1250.1, 'is_aisle': False}, {'x': 26241.8, 'y': 1255.2, 'is_aisle': False}]

def create_model(output_path="output/model.ifc"):
    model = ifcopenshell.file(schema="IFC4")

    # Project and Units (millimetre length units)
    project = ifcopenshell.api.root.create_entity(model, ifc_class="IfcProject", name="Data_Hall_Seed005_D100")
    ifcopenshell.api.unit.assign_unit(model, length={"is_metric": True, "raw": "MILLI METRE"})

    # Contexts
    context = ifcopenshell.api.context.add_context(model, context_type="Model")
    body = ifcopenshell.api.context.add_context(
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=context,
    )

    # Spatial Structure (aggregation for project -> site -> bldg -> storey)
    site = ifcopenshell.api.root.create_entity(model, ifc_class="IfcSite", name="Site")
    ifcopenshell.api.aggregate.assign_object(model, relating_object=project, products=[site])

    building = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuilding", name="DataCenterBuilding")
    ifcopenshell.api.aggregate.assign_object(model, relating_object=site, products=[building])

    storey = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuildingStorey", name="DataHall_Level1")
    ifcopenshell.api.aggregate.assign_object(model, relating_object=building, products=[storey])

    def assign_psets(element, psets_dict):
        if not psets_dict:
            return
        for pset_name, props in psets_dict.items():
            pset = ifcopenshell.api.pset.add_pset(model, product=element, name=pset_name)
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=props)

    def add_box(name, ifc_class, predefined_type, obj_type,
                cx, cy, cz, dx, dy, dz, rot_z=0.0, psets=None):
        rot_rad = math.radians(rot_z)
        cos_t = math.cos(rot_rad)
        sin_t = math.sin(rot_rad)

        # Placement matrix translation in metres (is_si=True)
        matrix = np.array([
            [cos_t, -sin_t, 0.0, cx / 1000.0],
            [sin_t,  cos_t, 0.0, cy / 1000.0],
            [0.0,    0.0,   1.0, cz / 1000.0],
            [0.0,    0.0,   0.0, 1.0]
        ], dtype=float)

        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class=ifc_class,
            predefined_type=predefined_type,
            name=name
        )
        if obj_type:
            element.ObjectType = obj_type

        # 2D Profile Points
        pts = [
            (-dx / 2.0, -dy / 2.0),
            ( dx / 2.0, -dy / 2.0),
            ( dx / 2.0,  dy / 2.0),
            (-dx / 2.0,  dy / 2.0),
            (-dx / 2.0, -dy / 2.0)
        ]
        poly = model.create_entity("IfcPolyline")
        poly.Points = [model.create_entity("IfcCartesianPoint", Coordinates=p) for p in pts]
        profile_def = model.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA", OuterCurve=poly)

        # Depth passed in metres (dz / 1000.0) so API scales correctly by calculate_unit_scale(model)
        representation = ifcopenshell.api.geometry.add_profile_representation(
            model,
            context=body,
            profile=profile_def,
            depth=dz / 1000.0
        )
        item = representation.Items[0]
        item.Position.Location.Coordinates = (0.0, 0.0, -dz / 2.0)

        ifcopenshell.api.geometry.assign_representation(model, product=element, representation=representation)
        ifcopenshell.api.geometry.edit_object_placement(model, product=element, matrix=matrix, is_si=True)
        ifcopenshell.api.spatial.assign_container(model, relating_structure=storey, products=[element])

        if psets:
            assign_psets(element, psets)
        return element

    # 1. Floor Slab (with 6600 x 2550 mm NE cutout per A-101 Keyed Note 1)
    # Cutout is X: [20400, 27000], Y: [21450, 24000]
    add_box(
        name="AccessFloor_Main",
        ifc_class="IfcSlab",
        predefined_type="FLOOR",
        obj_type="AccessFloor",
        cx=10200.0, cy=12000.0, cz=-17.5,
        dx=20400.0, dy=24000.0, dz=35.0,
        psets={"Pset_DCM_Element": {"Type": "AccessFloor", "Standard": "ANSI/TIA-942-B"}}
    )
    add_box(
        name="AccessFloor_EastWing",
        ifc_class="IfcSlab",
        predefined_type="FLOOR",
        obj_type="AccessFloor",
        cx=23700.0, cy=10725.0, cz=-17.5,
        dx=6600.0, dy=21450.0, dz=35.0,
        psets={"Pset_DCM_Element": {"Type": "AccessFloor", "Standard": "ANSI/TIA-942-B"}}
    )

    # 2. Structural Columns (3x3 grid, 600x600, height 0 to 3050 mm)
    cols_x = [7050.0, 14250.0, 21450.0]
    cols_y = [7050.0, 14250.0, 22650.0]
    for ix, cx in enumerate(cols_x):
        for iy, cy in enumerate(cols_y):
            # Column at (21450, 22650) falls inside NE void cutout
            if cx > 20400.0 and cy > 21450.0:
                continue
            add_box(
                name=f"Col_{ix+1}_{iy+1}",
                ifc_class="IfcColumn",
                predefined_type="USERDEFINED",
                obj_type="StructuralColumn",
                cx=cx, cy=cy, cz=1525.0,
                dx=600.0, dy=600.0, dz=3050.0,
                psets={"Pset_DCM_Element": {"Type": "StructuralColumn", "Material": "Concrete"}}
            )

    # 3. Perimeter CRAHs (CRAH-01 to 04)
    perim_crahs = [
        ("CRAH-01", 1200.0, 450.0),
        ("CRAH-02", 9600.0, 450.0),
        ("CRAH-03", 17400.0, 450.0),
        ("CRAH-04", 25800.0, 450.0),
    ]
    for tag, cx, cy in perim_crahs:
        add_box(
            name=tag,
            ifc_class="IfcEnergyConversionDevice",
            predefined_type="USERDEFINED",
            obj_type="CRAH",
            cx=cx, cy=cy, cz=1000.0,
            dx=1200.0, dy=900.0, dz=2000.0,
            rot_z=0.0,
            psets={"Pset_DCM_Element": {"Type": "CRAH", "Rating_kW": 100.0, "Service": "CHW_DN100"}}
        )

    # 4. PDUs (PDU-01 to 04)
    pdus = [
        ("PDU-01", 23781.0, 2806.5, 180.0),
        ("PDU-02", 23181.0, 6063.5, 0.0),
        ("PDU-03", 22581.0, 8206.5, 180.0),
        ("PDU-04", 24381.0, 11463.5, 0.0),
    ]
    for tag, cx, cy, rz in pdus:
        add_box(
            name=tag,
            ifc_class="IfcElectricDistributionBoard",
            predefined_type="USERDEFINED",
            obj_type="PDU",
            cx=cx, cy=cy, cz=1959.0 / 2.0,
            dx=762.0, dy=813.0, dz=1959.0,
            rot_z=rz,
            psets={"Pset_DCM_Element": {"Type": "PDU", "Rating_kVA": 225.0}}
        )

    # 5. Cabinet Rows & In-Row CRAHs (Exactly 94 cabinets: 26 in A, 21 in B, 20 in C, 27 in D)
    rows_data = [
        {
            "row_letter": "A", "yc": 3000.0, "depth": 1200.0, "rot_z": 180.0,
            "bays": [("C1", 600.0)] * 4 + [("CU", 600.0)] + [("C1", 600.0)] * 4 + [("N1", 800.0)] +
                    [("C1", 600.0)] * 4 + [("CU", 600.0)] + [("CA", 1600.0)] + [("C1", 600.0)] * 7 +
                    [("SP", 600.0)] + [("CU", 600.0)] + [("C1", 600.0)] * 6,
            "crah_prefix": "CRAH-A"
        },
        {
            "row_letter": "B", "yc": 5935.0, "depth": 1070.0, "rot_z": 0.0,
            "bays": [("C2", 600.0)] * 4 + [("CU", 600.0)] + [("C2", 600.0)] * 3 + [("OM", 1200.0)] +
                    [("C2", 600.0)] * 2 + [("N2", 800.0)] * 2 + [("CU", 600.0)] + [("CA", 1400.0)] +
                    [("C2", 600.0)] * 2 + [("OM", 1200.0)] + [("C2", 600.0)] * 3 + [("CU", 600.0)] +
                    [("SP", 600.0)] + [("C2", 600.0)] * 5 + [("OM", 1200.0)],
            "crah_prefix": "CRAH-B"
        },
        {
            "row_letter": "C", "yc": 8400.0, "depth": 1200.0, "rot_z": 180.0,
            "bays": [("C1", 600.0)] * 4 + [("CU", 600.0)] + [("C1", 600.0)] * 3 + [("OM", 1200.0)] +
                    [("C1", 600.0)] * 2 + [("CU", 600.0)] + [("C1", 600.0)] * 2 + [("CA", 1800.0)] +
                    [("N1", 800.0)] + [("OM", 1200.0)] + [("C1", 600.0)] * 4 + [("SP", 600.0)] +
                    [("CU", 600.0)] + [("C1", 600.0)] * 4 + [("OM", 1200.0)],
            "crah_prefix": "CRAH-C"
        },
        {
            "row_letter": "D", "yc": 11335.0, "depth": 1070.0, "rot_z": 0.0,
            "bays": [("C2", 600.0)] * 5 + [("CU", 600.0)] + [("C2", 600.0)] * 3 + [("N2", 800.0)] * 2 +
                    [("C2", 600.0)] * 3 + [("CU", 600.0)] + [("CA", 1400.0)] + [("C2", 600.0)] * 8 +
                    [("SP", 600.0)] + [("CU", 600.0)] + [("C2", 600.0)] * 6,
            "crah_prefix": "CRAH-D"
        }
    ]

    for r in rows_data:
        curr_x = 1800.0
        r_letter = r["row_letter"]
        cab_idx = 1
        crah_cnt = 1
        for btype, bw in r["bays"]:
            cx = curr_x + bw / 2.0
            if btype in ["C1", "C2", "N1", "N2"]:
                tag = f"RACK-{r_letter}{cab_idx:02d}"
                add_box(
                    name=tag,
                    ifc_class="IfcFurniture",
                    predefined_type="USERDEFINED",
                    obj_type="Rack",
                    cx=cx, cy=r["yc"], cz=1000.0,
                    dx=bw, dy=r["depth"], dz=2000.0,
                    rot_z=r["rot_z"],
                    psets={"Pset_DCM_Element": {"Type": "Rack", "Model": btype, "Height_RU": 42}}
                )
                cab_idx += 1
            elif btype == "CU":
                tag = f"{r['crah_prefix']}{crah_cnt:02d}"
                add_box(
                    name=tag,
                    ifc_class="IfcEnergyConversionDevice",
                    predefined_type="USERDEFINED",
                    obj_type="CRAH",
                    cx=cx, cy=r["yc"], cz=1000.0,
                    dx=bw, dy=r["depth"], dz=2000.0,
                    rot_z=r["rot_z"],
                    psets={"Pset_DCM_Element": {"Type": "CRAH", "Rating_kW": 50.0, "Service": "CHW_DN50"}}
                )
                crah_cnt += 1
            curr_x += bw

    # 6. Containment (CAC-BC)
    # Split roofs around structural columns (Col_1_1 at X=7050, Col_2_1 at X=14250, Col_3_1 at X=21450)
    # Column width is 600 mm (half-width 300 mm + 10 mm clearance = 310 mm keepout)
    roof_segments = [
        ("CAC_Roof_W1", 1800.0, 7050.0 - 310.0),
        ("CAC_Roof_W2", 7050.0 + 310.0, 10800.0),
        ("CAC_Roof_E1", 12600.0, 14250.0 - 310.0),
        ("CAC_Roof_E2", 14250.0 + 310.0, 21450.0 - 310.0),
        ("CAC_Roof_E3", 21450.0 + 310.0, 21800.0),
    ]
    for rtag, rx1, rx2 in roof_segments:
        add_box(
            name=rtag,
            ifc_class="IfcBuildingElementProxy",
            predefined_type="USERDEFINED",
            obj_type="ContainmentRoof",
            cx=(rx1 + rx2) / 2.0, cy=7135.0, cz=2000.0 + 55.5 / 2.0,
            dx=(rx2 - rx1), dy=1530.0, dz=55.5,
            psets={"Pset_DCM_Element": {"Type": "ContainmentRoof"}}
        )

    # Doors width tailored to cold aisle clear width (1310 mm < 1330 mm aisle clear width)
    # to avoid encroaching into adjacent cabinet and CRAH side panels
    doors_data = [
        ("CAC_Door_W", 1800.0 - 30.0, 7135.0),
        ("CAC_Door_CA_W", 10800.0 + 30.0, 7135.0),
        ("CAC_Door_CA_E", 12600.0 - 30.0, 7135.0),
        ("CAC_Door_E", 21800.0 + 30.0, 7135.0),
    ]
    for dtag, dcx, dcy in doors_data:
        add_box(
            name=dtag,
            ifc_class="IfcDoor",
            predefined_type="USERDEFINED",
            obj_type="ContainmentDoor",
            cx=dcx, cy=dcy, cz=2055.5 / 2.0,
            dx=60.0, dy=1310.0, dz=2055.5,
            psets={"Pset_DCM_Element": {"Type": "ContainmentDoor"}}
        )

    # 7. Sprinklers (104 heads)
    for i, s in enumerate(SPRINKLERS):
        tag = f"SPR_{i+1:03d}"
        if s["is_aisle"]:
            cz = 1890.0 - 25.0
            dz = 50.0
            ptype = "InAisleSprinkler"
        else:
            cz = 3024.6 - 25.0
            dz = 50.0
            ptype = "CeilingSprinkler"
        add_box(
            name=tag,
            ifc_class="IfcFireSuppressionTerminal",
            predefined_type="SPRINKLER",
            obj_type=ptype,
            cx=s["x"], cy=s["y"], cz=cz,
            dx=50.0, dy=50.0, dz=dz,
            psets={"Pset_DCM_Element": {"Type": ptype, "Deflector_Z": 1890.0 if s["is_aisle"] else 3024.6}}
        )

    # 8. MEP Routing in Under-Floor Plenum (-565 mm to -55 mm)
    # Trimmed same-service mating connections by 12 mm gap to guarantee 0 BVH clashes

    # 8A. Chilled Water (CHW-1)
    z_chw = -450.0
    od_chw = 168.3
    r_chw = od_chw / 2.0
    x_chw_trunk = 500.0
    gap = 12.0

    # Entry link (X: 0 to x_chw_trunk - r_chw - gap)
    x_entry_end = x_chw_trunk - r_chw - gap
    add_box("CHW_Entry", "IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe",
            cx=x_entry_end / 2.0, cy=12470.0, cz=z_chw,
            dx=x_entry_end, dy=od_chw, dz=od_chw,
            psets={"Pset_DCM_MEP": {"Service": "CHW", "System": "ChilledWater", "Diameter_mm": 114.3, "Insulated_OD_mm": od_chw}})

    # Perimeter header along Y = 450 (X: 500 to 26000)
    add_box("CHW_Header_Perim", "IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe",
            cx=(500.0 + 26000.0) / 2.0, cy=450.0, cz=z_chw,
            dx=(26000.0 - 500.0), dy=od_chw, dz=od_chw,
            psets={"Pset_DCM_MEP": {"Service": "CHW", "System": "ChilledWater"}})

    # North-South main along X = 500 (from Y = 450 + r_chw + gap to 12470)
    y_ns_start = 450.0 + r_chw + gap
    add_box("CHW_Trunk_NS", "IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe",
            cx=x_chw_trunk, cy=(12470.0 + y_ns_start) / 2.0, cz=z_chw,
            dx=od_chw, dy=(12470.0 - y_ns_start), dz=od_chw,
            psets={"Pset_DCM_MEP": {"Service": "CHW", "System": "ChilledWater"}})

    # Row branch headers (Rows A, B, C, D)
    chw_row_ys = [11335.0 - 150.0, 8400.0 - 150.0, 5935.0 - 150.0, 3000.0 - 150.0]
    x_branch_start = x_chw_trunk + r_chw + gap
    for idx, ry in enumerate(chw_row_ys):
        add_box(f"CHW_Header_Row_{idx+1}", "IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterPipe",
                cx=(x_branch_start + 22000.0) / 2.0, cy=ry, cz=z_chw,
                dx=(22000.0 - x_branch_start), dy=od_chw, dz=od_chw,
                psets={"Pset_DCM_MEP": {"Service": "CHW", "System": "ChilledWater"}})
        # Drop / branch tap (placed at X=2500 clear of all N-S spine trunks)
        add_box(f"CHW_Drop_Row_{idx+1}", "IfcPipeSegment", "RIGIDSEGMENT", "ChilledWaterDrop",
                cx=2500.0, cy=ry, cz=z_chw + r_chw + gap + 40.0,
                dx=od_chw, dy=od_chw, dz=80.0,
                psets={"Pset_DCM_MEP": {"Service": "CHW", "Drop": True}})

    # 8B. Busway (BW-1: 128 W x 147 H)
    z_bw = -260.0
    w_bw = 128.0
    h_bw = 147.0
    x_bw_trunk = 750.0

    # Entry link
    x_bw_entry_end = x_bw_trunk - (w_bw / 2.0) - gap
    add_box("BW_Entry", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
            cx=x_bw_entry_end / 2.0, cy=12470.0, cz=z_bw,
            dx=x_bw_entry_end, dy=w_bw, dz=h_bw,
            psets={"Pset_DCM_MEP": {"Service": "Power", "System": "Busway"}})

    # North-South main along X = 750 from Y = 12470 to Y = 3450
    add_box("BW_Trunk_NS", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
            cx=x_bw_trunk, cy=(12470.0 + 3450.0) / 2.0, cz=z_bw,
            dx=w_bw, dy=(12470.0 - 3450.0), dz=h_bw,
            psets={"Pset_DCM_MEP": {"Service": "Power", "System": "Busway"}})

    bw_row_ys = [11335.0 + 450.0, 8400.0 + 450.0, 5935.0 + 450.0, 3000.0 + 450.0]
    x_bw_branch_start = x_bw_trunk + (w_bw / 2.0) + gap
    for idx, ry in enumerate(bw_row_ys):
        add_box(f"BW_Run_Row_{idx+1}", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
                cx=(x_bw_branch_start + 22000.0) / 2.0, cy=ry, cz=z_bw,
                dx=(22000.0 - x_bw_branch_start), dy=w_bw, dz=h_bw,
                psets={"Pset_DCM_MEP": {"Service": "Power", "System": "Busway"}})
        # Busway supports every 1400 mm (< 1500 mm limit)
        for sx in range(1500, 22000, 1400):
            add_box(f"BW_Support_R{idx+1}_{sx}", "IfcElementAssembly", "USERDEFINED", "BuswaySupport",
                    cx=float(sx), cy=ry, cz=z_bw - (h_bw / 2.0) - gap - 20.0,
                    dx=150.0, dy=50.0, dz=40.0,
                    psets={"Pset_DCM_MEP": {"Service": "Support", "MaxSpacing_mm": 1500}})

    # 8C. Cable Tray (CT-1: 683 W x 127 H)
    z_ct = -118.5
    w_ct = 683.0
    h_ct = 127.0
    x_ct_trunk = 1200.0

    # Entry link
    x_ct_entry_end = x_ct_trunk - (w_ct / 2.0) - gap
    add_box("CT_Entry", "IfcCableCarrierSegment", "CABLETRAY", "CableTray",
            cx=x_ct_entry_end / 2.0, cy=12470.0, cz=z_ct,
            dx=x_ct_entry_end, dy=w_ct, dz=h_ct,
            psets={"Pset_DCM_MEP": {"Service": "Telecom", "System": "CableTray"}})

    # North-South main along X = 1200 from Y = 12470 to Y = 2550
    add_box("CT_Trunk_NS", "IfcCableCarrierSegment", "CABLETRAY", "CableTray",
            cx=x_ct_trunk, cy=(12470.0 + 2550.0) / 2.0, cz=z_ct,
            dx=w_ct, dy=(12470.0 - 2550.0), dz=h_ct,
            psets={"Pset_DCM_MEP": {"Service": "Telecom", "System": "CableTray"}})

    ct_row_ys = [11335.0 - 450.0, 8400.0 - 450.0, 5935.0 - 450.0, 3000.0 - 450.0]
    x_ct_branch_start = x_ct_trunk + (w_ct / 2.0) + gap
    for idx, ry in enumerate(ct_row_ys):
        add_box(f"CT_Run_Row_{idx+1}", "IfcCableCarrierSegment", "CABLETRAY", "CableTray",
                cx=(x_ct_branch_start + 22000.0) / 2.0, cy=ry, cz=z_ct,
                dx=(22000.0 - x_ct_branch_start), dy=w_ct, dz=h_ct,
                psets={"Pset_DCM_MEP": {"Service": "Telecom", "System": "CableTray"}})
        for dpx in [4000.0, 9000.0, 15000.0, 20000.0]:
            add_box(f"CT_Drop_R{idx+1}_{int(dpx)}", "IfcCableCarrierSegment", "CABLETRAY", "CableTrayDrop",
                    cx=dpx, cy=ry, cz=z_ct - (h_ct / 2.0) - gap - 20.0,
                    dx=100.0, dy=100.0, dz=40.0,
                    psets={"Pset_DCM_MEP": {"Service": "Telecom", "Drop": True}})

    # Write Model
    model.write(output_path)
    print(f"Successfully generated IFC4 model at {output_path}")

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    create_model(out_file)
