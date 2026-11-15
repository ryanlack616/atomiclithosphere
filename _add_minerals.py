"""Add 15 new minerals to explore.html MINERALS array and CELL_DATA."""
import re, sys

FILE = r'C:\rje\dev\atomiclithosphere\explore.html'
with open(FILE, encoding='utf-8') as f:
    src = f.read()

# ─────────────────────────────────────────────────────────────────────────────
# 1. MINERALS array – new entries to append (15 minerals)
# ─────────────────────────────────────────────────────────────────────────────
NEW_MINERALS = ','.join([
    # 1 Zircon
    '{"mineral_id":"MIN-ZIRCON","name":"Zircon","ideal_formula":"ZrSiO\u2084","mineral_group":"Silicates \u2014 Nesosilicates","crystal_system":"tetragonal","space_group":"I4\u2081/amd","mohs_hardness_min":7.5,"mohs_hardness_max":7.5,"density_min":4.6,"density_max":4.7,"streak":"white","luster":"adamantine","cleavage":"poor","fracture":"conchoidal","habit":"prismatic, bipyramidal","color_range":["colorless","yellow","red","brown","blue"],"environment":"igneous, metamorphic, sedimentary (detrital)","comp":{"wt_pct_oxide":{"ZrO2":67.24,"SiO2":32.76},"wt_pct_element":{"Zr":49.77,"Si":15.32,"O":34.91},"molar_mass":183.31,"formula_text":"ZrSiO\u2084"}}',
    # 2 Rutile
    '{"mineral_id":"MIN-RUTILE","name":"Rutile","ideal_formula":"TiO\u2082","mineral_group":"Oxides","crystal_system":"tetragonal","space_group":"P4\u2082/mnm","mohs_hardness_min":6,"mohs_hardness_max":6.5,"density_min":4.23,"density_max":4.25,"streak":"pale brown","luster":"adamantine to metallic","cleavage":"perfect {110}","fracture":"conchoidal","habit":"prismatic, acicular","color_range":["red-brown","black","golden","blue"],"environment":"igneous, metamorphic, sedimentary","comp":{"wt_pct_oxide":{"TiO2":100},"wt_pct_element":{"Ti":59.94,"O":40.06},"molar_mass":79.87,"formula_text":"TiO\u2082"}}',
    # 3 Corundum
    '{"mineral_id":"MIN-CORUNDUM","name":"Corundum","ideal_formula":"Al\u2082O\u2083","mineral_group":"Oxides","crystal_system":"trigonal","space_group":"R3\u0304c","mohs_hardness_min":9,"mohs_hardness_max":9,"density_min":3.99,"density_max":4.01,"streak":"white","luster":"adamantine to vitreous","cleavage":"none","fracture":"conchoidal","habit":"prismatic, tabular, rhombohedral","color_range":["colorless","blue","red","gray","brown"],"environment":"metamorphic, igneous, pegmatite","comp":{"wt_pct_oxide":{"Al2O3":100},"wt_pct_element":{"Al":52.93,"O":47.07},"molar_mass":101.96,"formula_text":"Al\u2082O\u2083"}}',
    # 4 Spinel
    '{"mineral_id":"MIN-SPINEL","name":"Spinel","ideal_formula":"MgAl\u2082O\u2084","mineral_group":"Oxides \u2014 Spinels","crystal_system":"cubic","space_group":"Fd3\u0304m","mohs_hardness_min":8,"mohs_hardness_max":8,"density_min":3.55,"density_max":3.63,"streak":"white","luster":"vitreous","cleavage":"none","fracture":"conchoidal","habit":"octahedral","color_range":["red","blue","green","colorless","black"],"environment":"metamorphic, igneous, pegmatite","comp":{"wt_pct_oxide":{"MgO":28.33,"Al2O3":71.67},"wt_pct_element":{"Mg":17.08,"Al":37.93,"O":44.99},"molar_mass":142.27,"formula_text":"MgAl\u2082O\u2084"}}',
    # 5 Beryl
    '{"mineral_id":"MIN-BERYL","name":"Beryl","ideal_formula":"Be\u2083Al\u2082Si\u2086O\u2081\u2088","mineral_group":"Silicates \u2014 Cyclosilicates","crystal_system":"hexagonal","space_group":"P6/mcc","mohs_hardness_min":7.5,"mohs_hardness_max":8,"density_min":2.63,"density_max":2.80,"streak":"white","luster":"vitreous","cleavage":"poor","fracture":"conchoidal","habit":"prismatic, hexagonal","color_range":["green","blue","pink","yellow","colorless"],"environment":"pegmatite, hydrothermal","comp":{"wt_pct_oxide":{"BeO":14.14,"Al2O3":19.01,"SiO2":66.85},"wt_pct_element":{"Be":5.03,"Al":10.04,"Si":31.35,"O":53.58},"molar_mass":537.53,"formula_text":"Be\u2083Al\u2082Si\u2086O\u2081\u2088"}}',
    # 6 Tourmaline
    '{"mineral_id":"MIN-TOURMALINE","name":"Tourmaline","ideal_formula":"NaFe\u2083Al\u2086(BO\u2083)\u2083Si\u2086O\u2081\u2088(OH)\u2084","mineral_group":"Silicates \u2014 Cyclosilicates","crystal_system":"trigonal","space_group":"R3m","mohs_hardness_min":7,"mohs_hardness_max":7.5,"density_min":3.0,"density_max":3.2,"streak":"white","luster":"vitreous","cleavage":"very poor","fracture":"conchoidal","habit":"prismatic, striated, hemimorphic","color_range":["black","green","blue","pink","multicolored"],"environment":"pegmatite, metamorphic, hydrothermal","comp":{"wt_pct_oxide":{"Na2O":2.1,"Fe2O3":17.5,"Al2O3":28.9,"B2O3":5.8,"SiO2":43.4,"H2O":1.3},"wt_pct_element":{"Na":1.56,"Fe":12.25,"Al":15.3,"B":1.81,"Si":20.28,"O":48.5,"H":0.3},"molar_mass":1004.3,"formula_text":"NaFe\u2083Al\u2086(BO\u2083)\u2083Si\u2086O\u2081\u2088(OH)\u2084"}}',
    # 7 Topaz
    '{"mineral_id":"MIN-TOPAZ","name":"Topaz","ideal_formula":"Al\u2082SiO\u2084(F,OH)\u2082","mineral_group":"Silicates \u2014 Nesosilicates","crystal_system":"orthorhombic","space_group":"Pbnm","mohs_hardness_min":8,"mohs_hardness_max":8,"density_min":3.49,"density_max":3.57,"streak":"white","luster":"vitreous","cleavage":"perfect {001}","fracture":"conchoidal","habit":"prismatic, striated","color_range":["colorless","blue","yellow","pink","orange"],"environment":"pegmatite, hydrothermal, rhyolite cavities","comp":{"wt_pct_oxide":{"Al2O3":55.4,"SiO2":26.1,"F":18.5},"wt_pct_element":{"Al":29.32,"Si":15.26,"O":34.77,"F":20.65},"molar_mass":184.05,"formula_text":"Al\u2082SiO\u2084F\u2082"}}',
    # 8 Pyrope garnet
    '{"mineral_id":"MIN-GARNET-PYR","name":"Pyrope","ideal_formula":"Mg\u2083Al\u2082(SiO\u2084)\u2083","mineral_group":"Silicates \u2014 Nesosilicates","crystal_system":"cubic","space_group":"Ia3\u0304d","mohs_hardness_min":7,"mohs_hardness_max":7.5,"density_min":3.56,"density_max":3.58,"streak":"white","luster":"vitreous","cleavage":"none","fracture":"conchoidal","habit":"dodecahedral","color_range":["deep red","purple","red-orange"],"environment":"metamorphic, mantle peridotite","comp":{"wt_pct_oxide":{"MgO":30.22,"Al2O3":25.29,"SiO2":44.49},"wt_pct_element":{"Mg":18.09,"Al":13.39,"Si":20.9,"O":47.62},"molar_mass":403.16,"formula_text":"Mg\u2083Al\u2082(SiO\u2084)\u2083"}}',
    # 9 Epidote
    '{"mineral_id":"MIN-EPIDOTE","name":"Epidote","ideal_formula":"Ca\u2082Al\u2082Fe(SiO\u2084)(Si\u2082O\u2087)O(OH)","mineral_group":"Silicates \u2014 Sorosilicates","crystal_system":"monoclinic","space_group":"P2\u2081/m","mohs_hardness_min":6,"mohs_hardness_max":7,"density_min":3.35,"density_max":3.45,"streak":"white","luster":"vitreous","cleavage":"perfect {001}","fracture":"uneven","habit":"prismatic, striated","color_range":["pistachio green","yellow-green","black"],"environment":"metamorphic, hydrothermal, contact metamorphic","comp":{"wt_pct_oxide":{"CaO":22.8,"Al2O3":24.0,"Fe2O3":15.1,"SiO2":37.2,"H2O":0.9},"wt_pct_element":{"Ca":16.3,"Al":12.7,"Fe":10.6,"Si":17.4,"O":42.7,"H":0.1},"molar_mass":483.23,"formula_text":"Ca\u2082Al\u2082Fe(SiO\u2084)(Si\u2082O\u2087)O(OH)"}}',
    # 10 Wollastonite
    '{"mineral_id":"MIN-WOLLASTONITE","name":"Wollastonite","ideal_formula":"CaSiO\u2083","mineral_group":"Silicates \u2014 Inosilicates","crystal_system":"triclinic","space_group":"P1\u0305","mohs_hardness_min":4.5,"mohs_hardness_max":5,"density_min":2.86,"density_max":3.09,"streak":"white","luster":"vitreous to silky","cleavage":"perfect {100}","fracture":"uneven","habit":"tabular, fibrous","color_range":["white","gray","colorless"],"environment":"contact metamorphic, calcareous metamorphic","comp":{"wt_pct_oxide":{"CaO":48.28,"SiO2":51.72},"wt_pct_element":{"Ca":34.5,"Si":24.18,"O":41.32},"molar_mass":116.17,"formula_text":"CaSiO\u2083"}}',
    # 11 Enstatite
    '{"mineral_id":"MIN-ENSTATITE","name":"Enstatite","ideal_formula":"MgSiO\u2083","mineral_group":"Silicates \u2014 Inosilicates","crystal_system":"orthorhombic","space_group":"Pbca","mohs_hardness_min":5.5,"mohs_hardness_max":6,"density_min":3.19,"density_max":3.21,"streak":"gray","luster":"vitreous","cleavage":"good {210}","fracture":"uneven","habit":"prismatic","color_range":["gray","white","green","brown"],"environment":"mafic igneous, metamorphic, meteorites","comp":{"wt_pct_oxide":{"MgO":40.08,"SiO2":59.92},"wt_pct_element":{"Mg":24.21,"Si":27.98,"O":47.81},"molar_mass":100.4,"formula_text":"MgSiO\u2083"}}',
    # 12 Chlorite
    '{"mineral_id":"MIN-CHLORITE","name":"Chlorite","ideal_formula":"(Mg,Fe)\u2085Al(AlSi\u2083)O\u2081\u2080(OH)\u2088","mineral_group":"Silicates \u2014 Phyllosilicates","crystal_system":"monoclinic","space_group":"C2/m","mohs_hardness_min":2,"mohs_hardness_max":2.5,"density_min":2.6,"density_max":3.3,"streak":"white","luster":"vitreous to pearly","cleavage":"perfect {001}","fracture":"\u2014","habit":"foliated, massive","color_range":["green","olive","gray","white"],"environment":"metamorphic, hydrothermal, alteration product","comp":{"wt_pct_oxide":{"MgO":35.6,"FeO":3.5,"Al2O3":16.8,"SiO2":32.7,"H2O":11.4},"wt_pct_element":{"Mg":21.5,"Fe":2.5,"Al":8.9,"Si":15.3,"O":49.8,"H":1.0},"molar_mass":555.8,"formula_text":"(Mg,Fe)\u2085Al(AlSi\u2083)O\u2081\u2080(OH)\u2088"}}',
    # 13 Anhydrite
    '{"mineral_id":"MIN-ANHYDRITE","name":"Anhydrite","ideal_formula":"CaSO\u2084","mineral_group":"Sulfates","crystal_system":"orthorhombic","space_group":"Amma","mohs_hardness_min":3,"mohs_hardness_max":3.5,"density_min":2.89,"density_max":2.98,"streak":"white","luster":"vitreous to pearly","cleavage":"perfect {010}, good {100}","fracture":"conchoidal","habit":"tabular, massive","color_range":["colorless","white","blue","gray"],"environment":"evaporite, hydrothermal","comp":{"wt_pct_oxide":{"CaO":41.19,"SO3":58.81},"wt_pct_element":{"Ca":29.44,"S":23.55,"O":47.01},"molar_mass":136.15,"formula_text":"CaSO\u2084"}}',
    # 14 Staurolite
    '{"mineral_id":"MIN-STAUROLITE","name":"Staurolite","ideal_formula":"Fe\u2082Al\u2089Si\u2084O\u2082\u2083(OH)","mineral_group":"Silicates \u2014 Nesosilicates","crystal_system":"monoclinic","space_group":"C2/m","mohs_hardness_min":7,"mohs_hardness_max":7.5,"density_min":3.65,"density_max":3.83,"streak":"white","luster":"vitreous to resinous","cleavage":"good {010}","fracture":"conchoidal","habit":"prismatic, cruciform twins","color_range":["brown","black","yellow-brown"],"environment":"medium-grade regional metamorphic","comp":{"wt_pct_oxide":{"Fe2O3":18.2,"Al2O3":52.9,"SiO2":27.5,"H2O":1.4},"wt_pct_element":{"Fe":12.7,"Al":28.0,"Si":12.8,"O":46.4,"H":0.1},"molar_mass":883.0,"formula_text":"Fe\u2082Al\u2089Si\u2084O\u2082\u2083(OH)"}}',
    # 15 Chrysotile
    '{"mineral_id":"MIN-CHRYSOTILE","name":"Chrysotile","ideal_formula":"Mg\u2083Si\u2082O\u2085(OH)\u2084","mineral_group":"Silicates \u2014 Phyllosilicates","crystal_system":"monoclinic","space_group":"Cc","mohs_hardness_min":3,"mohs_hardness_max":4,"density_min":2.53,"density_max":2.60,"streak":"white","luster":"silky","cleavage":"perfect {001}","fracture":"\u2014","habit":"fibrous, asbestiform","color_range":["white","green","yellow"],"environment":"metamorphic (ultramafic), hydrothermal","comp":{"wt_pct_oxide":{"MgO":43.63,"SiO2":44.54,"H2O":11.83},"wt_pct_element":{"Mg":26.32,"Si":20.27,"O":51.96,"H":1.46},"molar_mass":277.15,"formula_text":"Mg\u2083Si\u2082O\u2085(OH)\u2084"}}',
])

TALC_END = '"molar_mass":379.263,"formula_text":"Mg\u2083Si\u2084O\u2081\u2080(OH)\u2082"}}];'
assert TALC_END in src, 'TALC_END marker not found'
src = src.replace(TALC_END, '"molar_mass":379.263,"formula_text":"Mg\u2083Si\u2084O\u2081\u2080(OH)\u2082"}},' + NEW_MINERALS + '];', 1)
print('MINERALS: done')

# ─────────────────────────────────────────────────────────────────────────────
# 2. CELL_DATA – new entries to append (before closing };)
# ─────────────────────────────────────────────────────────────────────────────
NEW_CELL_DATA = """
  'MIN-ZIRCON': {
    label: 'ZrSiO\u2084 \u2014 I4\u2081/amd (zircon)',
    a: 1.9, system: 'tetragonal',
    atoms: [
      {sym:'Zr', pos:[0,0,0]},{sym:'Zr', pos:[0.5,0.5,0.5]},
      {sym:'Zr', pos:[0,0.5,0.75]},{sym:'Zr', pos:[0.5,0,0.25]},
      {sym:'Si', pos:[0,0,0.5]},{sym:'Si', pos:[0.5,0.5,0]},
      {sym:'Si', pos:[0,0.5,0.25]},{sym:'Si', pos:[0.5,0,0.75]},
      {sym:'O', pos:[0,0.17,0.34]},{sym:'O', pos:[0,0.83,0.34]},
      {sym:'O', pos:[0.5,0.33,0.84]},{sym:'O', pos:[0.5,0.67,0.84]},
      {sym:'O', pos:[0.17,0,0.66]},{sym:'O', pos:[0.83,0,0.66]},
      {sym:'O', pos:[0.33,0.5,0.16]},{sym:'O', pos:[0.67,0.5,0.16]},
    ],
  },
  'MIN-RUTILE': {
    label: 'TiO\u2082 \u2014 P4\u2082/mnm (rutile)',
    a: 1.8, system: 'tetragonal',
    atoms: [
      {sym:'Ti', pos:[0,0,0]},{sym:'Ti', pos:[0.5,0.5,0.5]},
      {sym:'O', pos:[0.31,0.31,0]},{sym:'O', pos:[0.69,0.69,0]},
      {sym:'O', pos:[0.19,0.81,0.5]},{sym:'O', pos:[0.81,0.19,0.5]},
    ],
  },
  'MIN-CORUNDUM': {
    label: 'Al\u2082O\u2083 \u2014 R3\u0304c (corundum)',
    a: 1.8, system: 'trigonal',
    atoms: [
      {sym:'Al', pos:[0,0,0.35]},{sym:'Al', pos:[0,0,0.15]},
      {sym:'Al', pos:[0.33,0.67,0.02]},{sym:'Al', pos:[0.67,0.33,0.68]},
      {sym:'O', pos:[0.31,0,0.25]},{sym:'O', pos:[0,0.31,0.25]},
      {sym:'O', pos:[0.69,0.69,0.25]},{sym:'O', pos:[0.69,0,0.75]},
      {sym:'O', pos:[0,0.69,0.75]},{sym:'O', pos:[0.31,0.31,0.75]},
    ],
  },
  'MIN-SPINEL': {
    label: 'MgAl\u2082O\u2084 \u2014 Fd3\u0304m (spinel)',
    a: 2.0, system: 'cubic',
    atoms: [
      {sym:'Mg', pos:[0.125,0.125,0.125]},{sym:'Mg', pos:[0.375,0.625,0.875]},
      {sym:'Mg', pos:[0.625,0.875,0.375]},{sym:'Mg', pos:[0.875,0.375,0.625]},
      {sym:'Al', pos:[0.5,0.5,0.5]},{sym:'Al', pos:[0.5,0.25,0.75]},
      {sym:'Al', pos:[0.75,0.5,0.25]},{sym:'Al', pos:[0.25,0.75,0.5]},
      {sym:'O', pos:[0.25,0.25,0.25]},{sym:'O', pos:[0.75,0.75,0.25]},
      {sym:'O', pos:[0.75,0.25,0.75]},{sym:'O', pos:[0.25,0.75,0.75]},
      {sym:'O', pos:[0,0,0]},{sym:'O', pos:[0.5,0.5,0]},
      {sym:'O', pos:[0.5,0,0.5]},{sym:'O', pos:[0,0.5,0.5]},
    ],
  },
  'MIN-BERYL': {
    label: 'Be\u2083Al\u2082Si\u2086O\u2081\u2088 \u2014 P6/mcc (beryl)',
    a: 1.9, system: 'hexagonal',
    atoms: [
      {sym:'Al', pos:[0,0,0.25]},{sym:'Al', pos:[0,0,0.75]},
      {sym:'Be', pos:[0.5,0,0.25]},{sym:'Be', pos:[0,0.5,0.25]},{sym:'Be', pos:[0.5,0.5,0.25]},
      {sym:'Be', pos:[0.5,0,0.75]},{sym:'Be', pos:[0,0.5,0.75]},{sym:'Be', pos:[0.5,0.5,0.75]},
      {sym:'Si', pos:[0.39,0.12,0]},{sym:'Si', pos:[0.27,0.39,0]},{sym:'Si', pos:[0.12,0.27,0]},
      {sym:'Si', pos:[0.39,0.12,0.5]},{sym:'Si', pos:[0.27,0.39,0.5]},{sym:'Si', pos:[0.12,0.27,0.5]},
      {sym:'O', pos:[0.31,0,0.1]},{sym:'O', pos:[0,0.31,0.1]},{sym:'O', pos:[0.31,0.31,0.1]},
      {sym:'O', pos:[0.45,0.18,0]},{sym:'O', pos:[0.18,0.45,0]},{sym:'O', pos:[0.27,0.27,0]},
    ],
  },
  'MIN-TOURMALINE': {
    label: 'NaFe\u2083Al\u2086(BO\u2083)\u2083Si\u2086O\u2081\u2088 \u2014 R3m (tourmaline)',
    a: 2.0, system: 'trigonal',
    atoms: [
      {sym:'Na', pos:[0,0,0.22]},
      {sym:'Fe', pos:[0.12,0.88,0.62]},{sym:'Fe', pos:[0.88,0,0.62]},{sym:'Fe', pos:[0,0.12,0.62]},
      {sym:'Al', pos:[0.3,0.26,0.61]},{sym:'Al', pos:[0.74,0.04,0.61]},{sym:'Al', pos:[0.96,0.7,0.61]},
      {sym:'Al', pos:[0.26,0.3,0.39]},{sym:'Al', pos:[0.04,0.74,0.39]},{sym:'Al', pos:[0.7,0.96,0.39]},
      {sym:'B', pos:[0.11,0.89,0.45]},{sym:'B', pos:[0.89,0,0.45]},{sym:'B', pos:[0,0.11,0.45]},
      {sym:'Si', pos:[0.19,0.81,0.81]},{sym:'Si', pos:[0.39,0.19,0.81]},{sym:'Si', pos:[0.81,0.61,0.81]},
      {sym:'Si', pos:[0.81,0.19,0.19]},{sym:'Si', pos:[0.19,0.61,0.19]},{sym:'Si', pos:[0.61,0.81,0.19]},
      {sym:'O', pos:[0,0.19,0.77]},{sym:'O', pos:[0.19,0,0.77]},{sym:'O', pos:[0.81,0.81,0.77]},
    ],
  },
  'MIN-TOPAZ': {
    label: 'Al\u2082SiO\u2084F\u2082 \u2014 Pbnm (topaz)',
    a: 1.8, system: 'orthorhombic',
    atoms: [
      {sym:'Al', pos:[0.17,0.17,0]},{sym:'Al', pos:[0.83,0.83,0]},
      {sym:'Al', pos:[0.33,0.67,0.5]},{sym:'Al', pos:[0.67,0.33,0.5]},
      {sym:'Si', pos:[0,0.5,0.25]},{sym:'Si', pos:[0,0.5,0.75]},
      {sym:'O', pos:[0.08,0.35,0.12]},{sym:'O', pos:[0.92,0.65,0.12]},
      {sym:'O', pos:[0.08,0.35,0.88]},{sym:'O', pos:[0.92,0.65,0.88]},
      {sym:'O', pos:[0,0.5,0.03]},{sym:'O', pos:[0,0.5,0.97]},
      {sym:'F', pos:[0.27,0,0.13]},{sym:'F', pos:[0.73,0,0.13]},
      {sym:'F', pos:[0.27,0,0.87]},{sym:'F', pos:[0.73,0,0.87]},
    ],
  },
  'MIN-GARNET-PYR': {
    label: 'Mg\u2083Al\u2082(SiO\u2084)\u2083 \u2014 Ia3\u0304d (pyrope)',
    a: 2.3, system: 'cubic',
    atoms: [
      {sym:'Mg', pos:[0.125,0,0.25]},{sym:'Mg', pos:[0.875,0,0.75]},
      {sym:'Mg', pos:[0.75,0.125,0]},{sym:'Mg', pos:[0.25,0.875,0]},
      {sym:'Mg', pos:[0,0.25,0.125]},{sym:'Mg', pos:[0,0.75,0.875]},
      {sym:'Al', pos:[0,0,0]},{sym:'Al', pos:[0.5,0,0.5]},
      {sym:'Al', pos:[0,0.5,0.5]},{sym:'Al', pos:[0.5,0.5,0]},
      {sym:'Si', pos:[0.375,0,0.25]},{sym:'Si', pos:[0.625,0,0.75]},
      {sym:'Si', pos:[0,0.375,0.25]},{sym:'Si', pos:[0,0.625,0.75]},
      {sym:'O', pos:[0.03,0.05,0.65]},{sym:'O', pos:[0.65,0.03,0.05]},
      {sym:'O', pos:[0.05,0.65,0.03]},{sym:'O', pos:[0.97,0.95,0.35]},
    ],
  },
  'MIN-EPIDOTE': {
    label: 'Ca\u2082Al\u2082Fe(SiO\u2084)(Si\u2082O\u2087)O(OH) \u2014 P2\u2081/m (epidote)',
    a: 1.9, system: 'monoclinic',
    atoms: [
      {sym:'Ca', pos:[0.76,0.25,0.39]},{sym:'Ca', pos:[0.24,0.75,0.61]},
      {sym:'Ca', pos:[0.62,0.25,0.06]},{sym:'Ca', pos:[0.38,0.75,0.94]},
      {sym:'Al', pos:[0,0,0.5]},{sym:'Al', pos:[0,0,0]},
      {sym:'Fe', pos:[0.5,0.5,0.5]},
      {sym:'Si', pos:[0.34,0.25,0.31]},{sym:'Si', pos:[0.66,0.75,0.69]},
      {sym:'Si', pos:[0.18,0.25,0.69]},{sym:'Si', pos:[0.82,0.75,0.31]},
      {sym:'O', pos:[0.1,0,0.4]},{sym:'O', pos:[0.9,0,0.6]},
      {sym:'O', pos:[0.25,0.5,0.2]},{sym:'O', pos:[0.75,0.5,0.8]},
      {sym:'O', pos:[0.5,0.25,0.5]},{sym:'O', pos:[0.5,0.75,0.5]},
    ],
  },
  'MIN-WOLLASTONITE': {
    label: 'CaSiO\u2083 \u2014 P1\u0305 (wollastonite)',
    a: 1.8, system: 'triclinic',
    atoms: [
      {sym:'Ca', pos:[0.24,0.91,0.32]},{sym:'Ca', pos:[0.76,0.09,0.68]},
      {sym:'Ca', pos:[0,0.5,0]},{sym:'Ca', pos:[0.5,0,0.5]},
      {sym:'Ca', pos:[0.5,0.5,0.5]},{sym:'Ca', pos:[0,0,0]},
      {sym:'Si', pos:[0.29,0.32,0.74]},{sym:'Si', pos:[0.71,0.68,0.26]},
      {sym:'Si', pos:[0.13,0.85,0.73]},{sym:'Si', pos:[0.87,0.15,0.27]},
      {sym:'Si', pos:[0.46,0.64,0.7]},{sym:'Si', pos:[0.54,0.36,0.3]},
      {sym:'O', pos:[0.3,0.15,0.62]},{sym:'O', pos:[0.7,0.85,0.38]},
      {sym:'O', pos:[0.18,0.44,0.82]},{sym:'O', pos:[0.82,0.56,0.18]},
    ],
  },
  'MIN-ENSTATITE': {
    label: 'MgSiO\u2083 \u2014 Pbca (enstatite)',
    a: 1.8, system: 'orthorhombic',
    atoms: [
      {sym:'Mg', pos:[0.37,0.65,0.87]},{sym:'Mg', pos:[0.63,0.35,0.13]},
      {sym:'Mg', pos:[0.13,0.15,0.37]},{sym:'Mg', pos:[0.87,0.85,0.63]},
      {sym:'Mg', pos:[0.37,0.65,0.37]},{sym:'Mg', pos:[0.63,0.35,0.63]},
      {sym:'Mg', pos:[0.13,0.15,0.87]},{sym:'Mg', pos:[0.87,0.85,0.13]},
      {sym:'Si', pos:[0.27,0.34,0.05]},{sym:'Si', pos:[0.73,0.66,0.95]},
      {sym:'Si', pos:[0.23,0.84,0.55]},{sym:'Si', pos:[0.77,0.16,0.45]},
      {sym:'O', pos:[0.11,0.34,0.08]},{sym:'O', pos:[0.89,0.66,0.92]},
      {sym:'O', pos:[0.37,0.5,0.06]},{sym:'O', pos:[0.63,0.5,0.94]},
    ],
  },
  'MIN-CHLORITE': {
    label: '(Mg,Fe)\u2085Al(AlSi\u2083)O\u2081\u2080(OH)\u2088 \u2014 C2/m (chlorite)',
    a: 1.8, system: 'monoclinic',
    atoms: [
      {sym:'Mg', pos:[0,0,0]},{sym:'Mg', pos:[0,0.5,0]},
      {sym:'Mg', pos:[0.5,0.25,0.5]},{sym:'Mg', pos:[0.5,0.75,0.5]},
      {sym:'Mg', pos:[0,0,0.5]},{sym:'Mg', pos:[0,0.5,0.5]},
      {sym:'Al', pos:[0.25,0,0.25]},{sym:'Al', pos:[0.75,0.5,0.25]},
      {sym:'Si', pos:[0,0.33,0.12]},{sym:'Si', pos:[0.5,0.83,0.12]},
      {sym:'Si', pos:[0,0.33,0.62]},{sym:'Si', pos:[0.5,0.83,0.62]},
      {sym:'O', pos:[0.18,0.17,0.1]},{sym:'O', pos:[0.82,0.67,0.1]},
      {sym:'O', pos:[0,0,0.18]},{sym:'O', pos:[0.5,0.5,0.18]},
      {sym:'O', pos:[0.18,0.17,0.6]},{sym:'O', pos:[0.82,0.67,0.6]},
    ],
  },
  'MIN-ANHYDRITE': {
    label: 'CaSO\u2084 \u2014 Amma (anhydrite)',
    a: 1.8, system: 'orthorhombic',
    atoms: [
      {sym:'Ca', pos:[0,0.5,0.5]},{sym:'Ca', pos:[0.5,0,0.5]},
      {sym:'Ca', pos:[0,0.5,0]},{sym:'Ca', pos:[0.5,0,0]},
      {sym:'S', pos:[0,0,0]},{sym:'S', pos:[0.5,0.5,0]},
      {sym:'S', pos:[0,0,0.5]},{sym:'S', pos:[0.5,0.5,0.5]},
      {sym:'O', pos:[0.15,0,0.08]},{sym:'O', pos:[0.85,0,0.08]},
      {sym:'O', pos:[0,0.15,0.92]},{sym:'O', pos:[0,0.85,0.92]},
      {sym:'O', pos:[0.65,0.5,0.58]},{sym:'O', pos:[0.35,0.5,0.58]},
      {sym:'O', pos:[0.5,0.65,0.42]},{sym:'O', pos:[0.5,0.35,0.42]},
    ],
  },
  'MIN-STAUROLITE': {
    label: 'Fe\u2082Al\u2089Si\u2084O\u2082\u2083(OH) \u2014 C2/m (staurolite)',
    a: 2.0, system: 'monoclinic',
    atoms: [
      {sym:'Fe', pos:[0.25,0.25,0]},{sym:'Fe', pos:[0.75,0.75,0]},
      {sym:'Al', pos:[0,0,0.25]},{sym:'Al', pos:[0,0.5,0.25]},
      {sym:'Al', pos:[0.5,0,0.25]},{sym:'Al', pos:[0.5,0.5,0.25]},
      {sym:'Al', pos:[0,0,0.75]},{sym:'Al', pos:[0,0.5,0.75]},
      {sym:'Al', pos:[0.5,0,0.75]},
      {sym:'Si', pos:[0.19,0,0]},{sym:'Si', pos:[0.81,0,0]},
      {sym:'Si', pos:[0.19,0.5,0.5]},{sym:'Si', pos:[0.81,0.5,0.5]},
      {sym:'O', pos:[0.1,0.2,0.12]},{sym:'O', pos:[0.9,0.8,0.12]},
      {sym:'O', pos:[0.3,0,0.08]},{sym:'O', pos:[0.7,0,0.08]},
      {sym:'O', pos:[0.15,0.35,0.95]},{sym:'O', pos:[0.85,0.65,0.95]},
    ],
  },
  'MIN-CHRYSOTILE': {
    label: 'Mg\u2083Si\u2082O\u2085(OH)\u2084 \u2014 Cc (chrysotile)',
    a: 1.8, system: 'monoclinic',
    atoms: [
      {sym:'Mg', pos:[0,0,0]},{sym:'Mg', pos:[0.5,0,0]},
      {sym:'Mg', pos:[0.25,0.5,0]},{sym:'Mg', pos:[0.75,0.5,0]},
      {sym:'Mg', pos:[0,0,0.5]},{sym:'Mg', pos:[0.5,0,0.5]},
      {sym:'Si', pos:[0,0.33,0.36]},{sym:'Si', pos:[0.5,0.33,0.36]},
      {sym:'Si', pos:[0,0.67,0.36]},{sym:'Si', pos:[0.5,0.67,0.36]},
      {sym:'O', pos:[0,0,0.27]},{sym:'O', pos:[0.5,0,0.27]},
      {sym:'O', pos:[0.25,0.5,0.27]},{sym:'O', pos:[0.75,0.5,0.27]},
      {sym:'O', pos:[0.17,0.17,0.42]},{sym:'O', pos:[0.67,0.17,0.42]},
      {sym:'O', pos:[0.17,0.83,0.42]},{sym:'O', pos:[0.67,0.83,0.42]},
    ],
  },
"""

CELL_END_MARKER = "    {sym:'O', pos:[0.83,0.15,0.43]},{sym:'O', pos:[0.33,0.65,0.93]},\n    ],\n  },\n};"
assert CELL_END_MARKER in src, 'CELL_END_MARKER not found'
src = src.replace(CELL_END_MARKER,
    "    {sym:'O', pos:[0.83,0.15,0.43]},{sym:'O', pos:[0.33,0.65,0.93]},\n    ],\n  }," + NEW_CELL_DATA + "};", 1)
print('CELL_DATA: done')

# ─────────────────────────────────────────────────────────────────────────────
# 3. ELEM_COLOR – add Zr, Be, B (Ti already present)
# ─────────────────────────────────────────────────────────────────────────────
OLD_ELEM_COLOR_END = '  Mn: 0xb04080, Zn: 0x7090a0, Cu: 0xc87020, Ni: 0x60a060,\n};'
NEW_ELEM_COLOR_END = '  Mn: 0xb04080, Zn: 0x7090a0, Cu: 0xc87020, Ni: 0x60a060,\n  Zr: 0x94e2e2, Be: 0xc2c2c2, B:  0xffb5b5,\n};'
assert OLD_ELEM_COLOR_END in src, 'ELEM_COLOR end not found'
src = src.replace(OLD_ELEM_COLOR_END, NEW_ELEM_COLOR_END, 1)
print('ELEM_COLOR: done')

# ─────────────────────────────────────────────────────────────────────────────
# 4. ELEM_RADIUS – add Zr, Be, B, Ti
# ─────────────────────────────────────────────────────────────────────────────
OLD_ELEM_RADIUS_END = '  F: 0.22, Cl: 0.30, H: 0.12, P: 0.24, Mn: 0.24,\n};'
NEW_ELEM_RADIUS_END = '  F: 0.22, Cl: 0.30, H: 0.12, P: 0.24, Mn: 0.24,\n  Ti: 0.26, Zr: 0.36, Be: 0.14, B: 0.14,\n};'
assert OLD_ELEM_RADIUS_END in src, 'ELEM_RADIUS end not found'
src = src.replace(OLD_ELEM_RADIUS_END, NEW_ELEM_RADIUS_END, 1)
print('ELEM_RADIUS: done')

# ─────────────────────────────────────────────────────────────────────────────
# 5. Badge CSS – add tetragonal
# ─────────────────────────────────────────────────────────────────────────────
OLD_BADGE = '    .gt-badge.triclinic  { background: rgba(192,90,53,0.12); color: var(--accent); border: 1px solid rgba(192,90,53,0.22); }'
NEW_BADGE = OLD_BADGE + '\n    .gt-badge.tetragonal { background: rgba(160,64,176,0.12); color: #c060e8; border: 1px solid rgba(160,64,176,0.22); }'
assert OLD_BADGE in src, 'badge CSS not found'
src = src.replace(OLD_BADGE, NEW_BADGE, 1)
print('badge CSS: done')

# ─────────────────────────────────────────────────────────────────────────────
# 6. Footer – update count
# ─────────────────────────────────────────────────────────────────────────────
OLD_FOOTER = 'AtomicLithosphere v0.4 \u00b7 20 minerals \u00b7 12 rocks \u00b7 12 specimens \u00b7 3D gallery'
NEW_FOOTER = 'AtomicLithosphere v0.5 \u00b7 35 minerals \u00b7 12 rocks \u00b7 12 specimens \u00b7 3D gallery'
assert OLD_FOOTER in src, 'footer not found'
src = src.replace(OLD_FOOTER, NEW_FOOTER, 1)
print('footer: done')

# ─────────────────────────────────────────────────────────────────────────────
# Write
# ─────────────────────────────────────────────────────────────────────────────
with open(FILE, 'w', encoding='utf-8') as f:
    f.write(src)
print('File written.')
