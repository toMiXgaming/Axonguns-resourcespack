// ===================================================================== AXON Shaders: ustawienia
// Każda linia z komentarzem w nawiasach kwadratowych to opcja w menu Irisa.
// Profile Low / Medium / High są w shaders.properties.

// --- Cienie
const int shadowMapResolution = 2048; // [1024 1536 2048 3072 4096]
const float shadowDistance = 96.0; // [48.0 64.0 96.0 128.0 160.0 192.0 256.0]
const float shadowDistanceRenderMul = 1.0;
const float sunPathRotation = -25.0; // [-40.0 -35.0 -30.0 -25.0 -20.0 -15.0 -10.0 0.0 10.0 20.0]
const bool shadowHardwareFiltering = true;
#define SHADOW_SAMPLES 8 // [4 8 16 24 32]
#define SHADOW_SOFTNESS 1.0 // [0.5 0.75 1.0 1.5 2.0]

// --- Oświetlenie
#define SUN_BRIGHTNESS 1.0 // [0.6 0.8 1.0 1.2 1.4]
#define AMBIENT_BRIGHTNESS 1.0 // [0.6 0.8 1.0 1.2 1.4]
#define BLOCKLIGHT_BRIGHTNESS 1.0 // [0.6 0.8 1.0 1.2 1.5 2.0]
#define NIGHT_DARKNESS 1 // [0 1 2]
#define HANDHELD_LIGHT
#define ROUNDED_EDGES
#define EDGE_ROUNDNESS 0.10 // [0.05 0.07 0.10 0.13 0.16 0.20]
#define EDGE_SHADING
#define SSAO 1 // [0 1 2 3]
#define SSAO_STRENGTH 1.0 // [0.5 0.75 1.0 1.25 1.5]

// --- Świat
#define WAVING_PLANTS
#define WAVING_LEAVES
#define WIND_STRENGTH 1.0 // [0.5 0.75 1.0 1.5 2.0]

// --- Woda
#define WATER_REFLECTIONS 1 // [0 1 2 3]
#define WATER_WAVES 1.0 // [0.0 0.5 1.0 1.5 2.0]
#define WATER_ALPHA 0.65 // [0.4 0.5 0.65 0.8]
#define WET_SURFACES

// --- Niebo i mgła
#define CLOUDS 1 // [0 1 2 3]
#define STARS
#define FOG_DENSITY 1.0 // [0.0 0.5 0.75 1.0 1.5 2.0]
#define GODRAYS 1 // [0 1 2 3]
#define GODRAYS_STRENGTH 1.0 // [0.5 0.75 1.0 1.5 2.0]

// --- Efekty ekranu
#define BLOOM
#define BLOOM_STRENGTH 1.0 // [0.5 0.75 1.0 1.5 2.0]
#define LENS_FLARE
#define FLARE_STRENGTH 0.4 // [0.2 0.3 0.4 0.6 0.8 1.0]
#define VIGNETTE
#define VIGNETTE_STRENGTH 0.4 // [0.2 0.3 0.4 0.5 0.6]
#define FILM_GRAIN
#define EXPOSURE 1.0 // [0.7 0.8 0.9 1.0 1.1 1.2 1.4]
#define SATURATION 1.0 // [0.7 0.8 0.9 1.0 1.1 1.2 1.3]
#define WARM_GRADE 1.0 // [0.0 0.5 1.0 1.5]
#define SHARPEN 0.3 // [0.0 0.15 0.3 0.5 0.7]
#define NIGHT_TINT
#define NOSTALGIA 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5]
#define LIGHT_LEAKS
#define CHROMATIC_ABERRATION

// --- Serwer AXON
#define LOW_HP_EFFECT
#define HURT_FLASH
#define RAID_SKY 1 // [0 1 2]

// --- Efekty specjalne (profil AXON)
#define VOLUMETRIC_LIGHT 0 // [0 1 2]
#define VL_STRENGTH 1.0 // [0.5 0.75 1.0 1.5 2.0]
//#define CLOUD_SHADOWS
//#define CLOUD_LIGHTING
//#define AURORA
//#define SHOOTING_STARS
//#define RAINBOW
//#define TWILIGHT_GLOW
//#define WATER_PLUS
//#define LEAF_GLOW
//#define TORCH_FLICKER
//#define AMBIENT_PARTICLES
//#define RAIN_DROPS
//#define HEAT_HAZE
#define LIGHTNING_FLASH
#define STATUS_FX
