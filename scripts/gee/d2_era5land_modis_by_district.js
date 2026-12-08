// D2 - ERA5-Land (soil moisture, 2 m temperature) and MODIS NDVI monthly means by PRMN district.
// Thesis: predicting internal displacement in Somalia (ADR-0004, amendment 1, family F1).
// Run in the Google Earth Engine Code Editor. Steps are in docs/15_DESCARGAS_MANUALES.md.
// Output: two CSV files exported to Google Drive (folder somdisp_gee). Nothing here computes anomalies:
// climatologies (1981-2017 / 2000-2017) and z-scores are computed later in Python with past data only.

var ASSET = 'projects/YOUR_CLOUD_PROJECT/assets/somdisp_districts';  // <-- replace with the path of your uploaded asset
var districts = ee.FeatureCollection(ASSET).select(['district']);  // 74 polygons (Badhan/Dhahar are added in Python)
var END = '2026-12-01';  // exclusive end date; the collections stop earlier by themselves

// ---------- ERA5-Land monthly aggregates (11 km) ----------
var era = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR')  // monthly ERA5-Land in GEE
  .filterDate('1981-01-01', END)  // same start as the CHIRPS climatology
  .select(['volumetric_soil_water_layer_1',  // soil water 0-7 cm (m3/m3)
           'volumetric_soil_water_layer_2',  // soil water 7-28 cm
           'volumetric_soil_water_layer_3',  // soil water 28-100 cm
           'temperature_2m',                 // monthly mean 2 m temperature (K)
           'temperature_2m_max']);           // monthly mean of daily maxima (K)

var eraTable = era.map(function (img) {  // one reduction per monthly image
  var month = ee.Date(img.get('system:time_start')).format('YYYY-MM');  // month label
  return img.reduceRegions({  // district statistics
    collection: districts,  // the 74 polygons
    reducer: ee.Reducer.mean().unweighted(),  // plain mean of pixels whose centre is inside (same rule as CHIRPS)
    scale: 11132,  // native ERA5-Land resolution
    tileScale: 4  // more memory per tile
  }).map(function (f) { return f.set('month', month); });  // attach the month
}).flatten();  // one row per district x month

Export.table.toDrive({  // write the CSV to Google Drive
  collection: eraTable,  // the table
  description: 'somdisp_era5land_district_month',  // task name
  folder: 'somdisp_gee',  // Drive folder
  fileFormat: 'CSV',  // format
  selectors: ['district', 'month', 'volumetric_soil_water_layer_1', 'volumetric_soil_water_layer_2',
              'volumetric_soil_water_layer_3', 'temperature_2m', 'temperature_2m_max']  // fixed column order
});

// ---------- MODIS Terra MOD13A3 monthly NDVI (1 km) ----------
var ndvi = ee.ImageCollection('MODIS/061/MOD13A3')  // monthly vegetation indices
  .filterDate('2000-02-01', END)  // whole archive
  .select('NDVI');  // NDVI only (scale 0.0001 applied in Python)

var ndviTable = ndvi.map(function (img) {  // one reduction per month
  var month = ee.Date(img.get('system:time_start')).format('YYYY-MM');  // month label
  return img.reduceRegions({  // district statistics
    collection: districts,  // the 74 polygons
    reducer: ee.Reducer.mean().unweighted().combine({  // mean NDVI ...
      reducer2: ee.Reducer.count(), sharedInputs: true}),  // ... and number of valid pixels
    scale: 1000,  // native MODIS resolution
    tileScale: 4  // more memory per tile
  }).map(function (f) { return f.set('month', month); });  // attach the month
}).flatten();  // one row per district x month

Export.table.toDrive({  // write the CSV to Google Drive
  collection: ndviTable,  // the table
  description: 'somdisp_modis_ndvi_district_month',  // task name
  folder: 'somdisp_gee',  // Drive folder
  fileFormat: 'CSV',  // format
  selectors: ['district', 'month', 'mean', 'count']  // mean = raw NDVI x 10000, count = valid pixels
});
