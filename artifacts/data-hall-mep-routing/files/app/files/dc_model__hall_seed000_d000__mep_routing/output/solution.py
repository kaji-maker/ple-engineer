#!/usr/bin/env python3
"""
Coordinated MEP Routing and Coordination Background Generator
dc_model: hall_seed000_d000
Authoritative generator script writing IFC4 model to sys.argv[1].
"""
import sys
import os
import math
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcopenshell.api.context
import ifcopenshell.api.geometry
import ifcopenshell.api.spatial
import ifcopenshell.api.system
import ifcopenshell.api.pset

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "/filesystem/dc_model__hall_seed000_d000__mep_routing/output/model.ifc"

def create_model(out_path):
    f = ifcopenshell.file(schema="IFC4")
    
    # 1. Project & Units (Project length = MILLIMETRE)
    project = ifcopenshell.api.root.create_entity(f, ifc_class="IfcProject", name="DataHall_MDC2026_014")
    
    length_unit = ifcopenshell.api.unit.add_si_unit(f, unit_type="LENGTHUNIT", prefix="MILLI")
    area_unit = ifcopenshell.api.unit.add_si_unit(f, unit_type="AREAUNIT")
    volume_unit = ifcopenshell.api.unit.add_si_unit(f, unit_type="VOLUMEUNIT")
    ifcopenshell.api.unit.assign_unit(f, units=[length_unit, area_unit, volume_unit])
    
    context = ifcopenshell.api.context.add_context(f, context_type="Model")
    body = ifcopenshell.api.context.add_context(
        f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=context
    )
    
    # Spatial Hierarchy
    site = ifcopenshell.api.root.create_entity(f, ifc_class="IfcSite", name="MeridianDC")
    ifcopenshell.api.aggregate.assign_object(f, relating_object=project, products=[site])
    
    building = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuilding", name="Building_1")
    ifcopenshell.api.aggregate.assign_object(f, relating_object=site, products=[building])
    
    storey = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuildingStorey", name="DataHall_1")
    ifcopenshell.api.aggregate.assign_object(f, relating_object=building, products=[storey])
    
    # MEP Distribution Systems
    sys_tray = ifcopenshell.api.system.add_system(f, ifc_class="IfcDistributionSystem")
    sys_tray.Name = "TelecomCableTraySystem"
    
    sys_busway = ifcopenshell.api.system.add_system(f, ifc_class="IfcDistributionSystem")
    sys_busway.Name = "PowerBuswaySystem"
    
    sys_chw = ifcopenshell.api.system.add_system(f, ifc_class="IfcDistributionSystem")
    sys_chw.Name = "ChilledWaterSystem"

    def add_dcm_pset(elem, pset_name, properties):
        pset = ifcopenshell.api.pset.add_pset(f, product=elem, name=pset_name)
        ifcopenshell.api.pset.edit_pset(f, pset=pset, properties=properties)

    def create_box(name, ifc_class, predefined_type, object_type, dx, dy, dz, x, y, z, rotation_deg=0):
        element = ifcopenshell.api.root.create_entity(
            f, ifc_class=ifc_class, predefined_type=predefined_type, name=name
        )
        if object_type:
            element.ObjectType = object_type
            
        profile = f.create_entity(
            "IfcRectangleProfileDef",
            ProfileType="AREA",
            XDim=float(dx),
            YDim=float(dy)
        )
        extrusion = f.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=f.create_entity(
                "IfcAxis2Placement3D",
                Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
                Axis=f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
                RefDirection=f.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
            ),
            ExtrudedDirection=f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
            Depth=float(dz)
        )
        shape = f.create_entity("IfcShapeRepresentation",
            ContextOfItems=body,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=[extrusion]
        )
        product_def = f.create_entity("IfcProductDefinitionShape", Representations=[shape])
        element.Representation = product_def
        
        rad = math.radians(rotation_deg)
        c, s = math.cos(rad), math.sin(rad)
        cx_m = (x + dx / 2.0) / 1000.0
        cy_m = (y + dy / 2.0) / 1000.0
        cz_m = z / 1000.0
        
        matrix = np.array([
            [c, -s, 0.0, cx_m],
            [s,  c, 0.0, cy_m],
            [0.0, 0.0, 1.0, cz_m],
            [0.0, 0.0, 0.0, 1.0]
        ])
        
        ifcopenshell.api.geometry.edit_object_placement(f, product=element, matrix=matrix, is_si=True)
        ifcopenshell.api.spatial.assign_container(f, relating_structure=storey, products=[element])
        return element

    # 1. Floor Slab (27000 x 21000 x 35, Z=-35..0)
    floor = create_box("AccessFloor", "IfcSlab", "FLOOR", "AccessFloor", 27000, 21000, 35, 0, 0, -35)
    add_dcm_pset(floor, "Pset_DCM_BuildingElement", {"Construction": "AccessFloorPanel", "Thickness": 35.0})

    # 2. Structural Columns (6 columns, 600x600, Z=0..3600)
    col_coords = [
        (8400, 8400), (16800, 8400), (25200, 8400),
        (8400, 16800), (16800, 16800), (25200, 16800)
    ]
    for i, (cx, cy) in enumerate(col_coords, 1):
        col = create_box(f"Column_{i:02d}", "IfcColumn", "COLUMN", "StructuralColumn", 600, 600, 3600, cx - 300, cy - 300, 0)
        add_dcm_pset(col, "Pset_DCM_Column", {"Structural": True, "Width": 600.0, "Depth": 600.0})

    # 3. Cabinets (128 units: 119 x C1 @ 600x1200, 9 x N1 @ 800x1200)
    rows_data = {
        'A': {
            'y_sw': 2400, 'facing': 'S',
            'seq': ['C1']*4 + ['CU'] + ['C1']*3 + ['N1'] + ['C1']*3 + ['CU'] + ['CA'] + ['C1']*6 + ['SP'] + ['CU'] + ['C1']*5
        },
        'B': {
            'y_sw': 5400, 'facing': 'N',
            'seq': ['C1']*4 + ['CU'] + ['C1']*5 + ['N1']*2 + ['CU'] + ['CA'] + ['C1']*7 + ['SP'] + ['CU'] + ['C1']*5
        },
        'C': {
            'y_sw': 7800, 'facing': 'S',
            'seq': ['C1']*3 + ['CU'] + ['C1']*6 + ['STR1'] + ['CU'] + ['CA'] + ['N1'] + ['C1']*4 + ['CU'] + ['SP'] + ['C1'] + ['STR2'] + ['C1']*3
        },
        'D': {
            'y_sw': 10800, 'facing': 'N',
            'seq': ['C1']*4 + ['CU'] + ['C1']*3 + ['N1']*2 + ['C1']*2 + ['CU'] + ['CA'] + ['C1']*7 + ['SP'] + ['CU'] + ['C1']*5
        },
        'E': {
            'y_sw': 13200, 'facing': 'S',
            'seq': ['C1']*4 + ['CU'] + ['C1']*5 + ['N1'] + ['C1'] + ['CU'] + ['CA'] + ['C1']*6 + ['SP'] + ['CU'] + ['C1']*5
        },
        'F': {
            'y_sw': 16200, 'facing': 'N',
            'seq': ['C1']*4 + ['CU'] + ['C1']*5 + ['STR1'] + ['CU'] + ['CA'] + ['N1']*2 + ['C1']*5 + ['SP'] + ['STR2'] + ['CU'] + ['C1']*4
        }
    }

    crah_count = 0
    rack_count = 0

    for r_name, r_info in rows_data.items():
        y_sw = r_info['y_sw']
        rot = 180 if r_info['facing'] == 'S' else 0
        x_curr = 1800
        for item in r_info['seq']:
            if item == 'CA':
                x_curr = 11400
                continue
            elif item == 'SP':
                x_curr += 600
                continue
            elif item == 'STR1':
                x_curr += 1200
                continue
            elif item == 'STR2':
                x_curr += 1200 if r_name == 'C' else 600
                continue
            elif item == 'CU':
                crah_count += 1
                crah_elem = create_box(
                    f"CRAH_InRow_{r_name}_{crah_count:02d}", "IfcUnitaryEquipment", "USERDEFINED", "CRAH",
                    600, 1200, 2000, x_curr, y_sw, 0, rot
                )
                add_dcm_pset(crah_elem, "Pset_DCM_CRAH", {"Type": "InRow", "Row": r_name, "CoolingCapacity_kW": 50.0})
                x_curr += 600
            elif item == 'C1':
                rack_count += 1
                rack_elem = create_box(
                    f"Rack_{r_name}_{rack_count:03d}", "IfcFurniture", "USERDEFINED", "Rack",
                    600, 1200, 2000, x_curr, y_sw, 0, rot
                )
                add_dcm_pset(rack_elem, "Pset_DCM_Rack", {"Model": "C1", "Row": r_name, "Facing": r_info['facing']})
                x_curr += 600
            elif item == 'N1':
                rack_count += 1
                rack_elem = create_box(
                    f"Rack_{r_name}_{rack_count:03d}", "IfcFurniture", "USERDEFINED", "Rack",
                    800, 1200, 2000, x_curr, y_sw, 0, rot
                )
                add_dcm_pset(rack_elem, "Pset_DCM_Rack", {"Model": "N1", "Row": r_name, "Facing": r_info['facing']})
                x_curr += 800

    # 4. Perimeter CRAHs (4 units @ 1200x900x2000)
    perim_crahs = [
        ("CRAH-01", 600, 0),
        ("CRAH-02", 9000, 0),
        ("CRAH-03", 16800, 0),
        ("CRAH-04", 24600, 0)
    ]
    for tag, px, py in perim_crahs:
        pcrah = create_box(tag, "IfcUnitaryEquipment", "USERDEFINED", "CRAH", 1200, 900, 2000, px, py, 0, 0)
        add_dcm_pset(pcrah, "Pset_DCM_CRAH", {"Type": "Perimeter", "CoolingCapacity_kW": 100.0})

    # 5. PDUs (6 units @ 762x813x1959)
    pdus = [
        ("PDU-01", 21000, 2400),
        ("PDU-02", 21600, 5400),
        ("PDU-03", 21000, 7800),
        ("PDU-04", 21600, 10800),
        ("PDU-05", 21000, 13200),
        ("PDU-06", 21600, 16200)
    ]
    for tag, px, py in pdus:
        pdu = create_box(tag, "IfcElectricDistributionBoard", "USERDEFINED", "PDU", 762, 813, 1959, px, py, 0, 0)
        add_dcm_pset(pdu, "Pset_DCM_PDU", {"Capacity_kVA": 225.0, "WorkingSpaceClear": 900.0})

    # 6. Cold Aisle Containment (CAC-BC and CAC-DE)
    for aisle, y_min in [("CAC-BC", 6500), ("CAC-DE", 11900)]:
        r1 = create_box(f"{aisle}_Roof_West", "IfcCovering", "CEILING", "ContainmentRoof", 8200, 1400, 55.5, 1800, y_min, 2000)
        r2 = create_box(f"{aisle}_Roof_East", "IfcCovering", "CEILING", "ContainmentRoof", 8400, 1400, 55.5, 11400, y_min, 2000)
        add_dcm_pset(r1, "Pset_DCM_Containment", {"Aisle": aisle, "UndersideElevation": 2000.0})
        add_dcm_pset(r2, "Pset_DCM_Containment", {"Aisle": aisle, "UndersideElevation": 2000.0})

    # 7. Sprinklers (63 ceiling + 16 aisle = 79 heads)
    head_id = 0
    for gx in range(1500, 27000, 3000):
        for gy in range(1500, 21000, 3000):
            hx, hy = float(gx), float(gy)
            for cx, cy in col_coords:
                if abs(hx - cx) <= 450 and abs(hy - cy) <= 450:
                    hx = cx - 500.0
                    hy = cy - 500.0
            head_id += 1
            sp = create_box(f"Sprinkler_Ceiling_{head_id:02d}", "IfcFireSuppressionTerminal", "SPRINKLER", "SprinklerHead", 50, 50, 50, hx - 25, hy - 25, 3524.6)
            add_dcm_pset(sp, "Pset_DCM_Sprinkler", {"Location": "Ceiling", "DeflectorElevation": 3574.6})

    aisle_head_id = 0
    for ay in [7200, 12600]:
        for ax in [3000, 5000, 7000, 9000, 12500, 14500, 16500, 18500]:
            aisle_head_id += 1
            asp = create_box(f"Sprinkler_Aisle_{aisle_head_id:02d}", "IfcFireSuppressionTerminal", "SPRINKLER", "SprinklerHead", 50, 50, 50, ax - 25, ay - 25, 1840)
            add_dcm_pset(asp, "Pset_DCM_Sprinkler", {"Location": "ContainmentAisle", "DeflectorElevation": 1890.0})

    # ==========================================
    # OVERHEAD & UNDER-FLOOR MEP ROUTING
    # A. Cable Tray (CT-1): Under-floor plenum, Z = [-400, -273] mm
    # B. Busway (BW-1): Overhead Tier 1, Z = [2620, 2767] mm
    # C. Chilled Water (CHW-1): Overhead Tier 2, Z = [2850, 3018.3] mm
    # ==========================================

    # A. Cable Tray (CT-1) in under-floor plenum
    ct_elements = []
    ct_entry = create_box("CT_Entry", "IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray",
                          548.5, 683, 127, 0, 9000 - 341.5, -400)
    ct_trunk = create_box("CT_Trunk", "IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray",
                          683, 15400, 127, 900 - 341.5, 2400, -400)
    ct_elements.extend([ct_entry, ct_trunk])

    row_y_centers = {'A': 3000, 'B': 6000, 'C': 8400, 'D': 11400, 'E': 13800, 'F': 16800}
    for r_name, ry in row_y_centers.items():
        ct_row = create_box(f"CT_Row_{r_name}", "IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray",
                            18248.5, 683, 127, 1251.5, ry - 341.5, -400)
        add_dcm_pset(ct_row, "Pset_DCM_Pathway", {"Service": "Telecom", "Width": 683.0, "Height": 127.0})
        ct_elements.append(ct_row)

    ifcopenshell.api.system.assign_system(f, products=ct_elements, system=sys_tray)
    p_ct_entry = ifcopenshell.api.system.add_port(f, element=ct_entry)
    p_ct_trunk = ifcopenshell.api.system.add_port(f, element=ct_trunk)
    ifcopenshell.api.system.connect_port(f, port1=p_ct_entry, port2=p_ct_trunk)

    for ct_row in ct_elements[2:]:
        p_row = ifcopenshell.api.system.add_port(f, element=ct_row)
        p_tr = ifcopenshell.api.system.add_port(f, element=ct_trunk)
        ifcopenshell.api.system.connect_port(f, port1=p_row, port2=p_tr)

    # B. Busway (BW-1) Overhead Tier 1 (Z = [2620, 2767])
    bw_elements = []
    bw_entry = create_box("BW_Entry", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
                          1576, 128, 147, 0, 9900 - 64, 2620)
    bw_trunk = create_box("BW_Trunk", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
                          128, 15400, 147, 1650 - 64, 2400, 2620)
    bw_elements.extend([bw_entry, bw_trunk])

    row_y_bw = {'A': 3400, 'B': 6400, 'C': 8800, 'D': 11800, 'E': 14200, 'F': 16300}
    for r_name, ry in row_y_bw.items():
        bw_row = create_box(f"BW_Row_{r_name}", "IfcCableCarrierSegment", "USERDEFINED", "Busway",
                            17776, 128, 147, 1724, ry - 64, 2620)
        add_dcm_pset(bw_row, "Pset_DCM_Pathway", {"Service": "Power", "Width": 128.0, "Height": 147.0})
        bw_elements.append(bw_row)

    ifcopenshell.api.system.assign_system(f, products=bw_elements, system=sys_busway)
    p_bw_entry = ifcopenshell.api.system.add_port(f, element=bw_entry)
    p_bw_trunk = ifcopenshell.api.system.add_port(f, element=bw_trunk)
    ifcopenshell.api.system.connect_port(f, port1=p_bw_entry, port2=p_bw_trunk)

    for bw_row in bw_elements[2:]:
        p_row = ifcopenshell.api.system.add_port(f, element=bw_row)
        p_tr = ifcopenshell.api.system.add_port(f, element=bw_trunk)
        ifcopenshell.api.system.connect_port(f, port1=p_row, port2=p_tr)

    # C. Chilled Water (CHW-1) Overhead Tier 2 (Z = [2850, 3018.3])
    chw_elements = []
    chw_entry = create_box("CHW_Entry", "IfcPipeSegment", "PIPESEGMENT", "ChilledWaterPipe",
                           305.85, 168.3, 168.3, 0, 9900 - 84.15, 2850)
    chw_trunk = create_box("CHW_Trunk", "IfcPipeSegment", "PIPESEGMENT", "ChilledWaterPipe",
                           168.3, 16900, 168.3, 400 - 84.15, 500, 2850)
    chw_perim = create_box("CHW_Perimeter", "IfcPipeSegment", "PIPESEGMENT", "ChilledWaterPipe",
                           25005.85, 168.3, 168.3, 494.15, 500 - 84.15, 2850)
    chw_elements.extend([chw_entry, chw_trunk, chw_perim])

    row_y_chw = {'A': 3000, 'B': 6000, 'C': 8850, 'D': 11400, 'E': 13800, 'F': 17250}
    for r_name, ry in row_y_chw.items():
        chw_row = create_box(f"CHW_Row_{r_name}", "IfcPipeSegment", "PIPESEGMENT", "ChilledWaterPipe",
                             19005.85, 168.3, 168.3, 494.15, ry - 84.15, 2850)
        add_dcm_pset(chw_row, "Pset_DCM_Pathway", {"Service": "ChilledWater", "NominalDiameter": 100.0, "InsulatedOD": 168.3})
        chw_elements.append(chw_row)

    ifcopenshell.api.system.assign_system(f, products=chw_elements, system=sys_chw)
    p_chw_entry = ifcopenshell.api.system.add_port(f, element=chw_entry)
    p_chw_trunk = ifcopenshell.api.system.add_port(f, element=chw_trunk)
    ifcopenshell.api.system.connect_port(f, port1=p_chw_entry, port2=p_chw_trunk)

    for chw_branch in chw_elements[2:]:
        p_br = ifcopenshell.api.system.add_port(f, element=chw_branch)
        p_tr = ifcopenshell.api.system.add_port(f, element=chw_trunk)
        ifcopenshell.api.system.connect_port(f, port1=p_br, port2=p_tr)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    f.write(out_path)
    print(f"Successfully generated coordinated IFC4 model at: {out_path}")
    return f

if __name__ == "__main__":
    create_model(OUT_PATH)
