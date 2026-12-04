/** Crop discovery metadata only: no prices, stock, implied variety or live-market claims.
 * Photographs identify the crop. Render attribution and license links when used.
 * Sources: docs/mandi-image-provenance.json and IMAGE-SOURCES.md.
 */
export type MandiCategory = "Cereals" | "Pulses" | "Vegetables" | "Fruits" | "Oilseeds" | "Spices" | "Commercial Crops"
export interface CropVisual {
  id: string; name: string; hindiName: string; category: MandiCategory; aliases: string[]
  image: string; imageAlt: string; sourceUrl: string; credit: string; license: string
  licenseUrl: string; checkedOn: string; modifications: string; imageNote: string
}
export const MANDI_CROPS: CropVisual[] = [
  {
    "id": "wheat",
    "name": "Wheat",
    "hindiName": "गेहूँ",
    "category": "Cereals",
    "aliases": [
      "wheat",
      "gehu",
      "gehun",
      "गेहूं",
      "गेहूँ"
    ],
    "imageAlt": "Wheat growing in a field",
    "image": "/images/crops/punjab-wheat-field.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Wheat_field_in_Phagwara_Punjab_India.jpg",
    "credit": "Sixtybolts",
    "license": "CC BY-SA 2.0",
    "licenseUrl": "https://creativecommons.org/licenses/by-sa/2.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Existing local WebP; author/license corrected against Commons source on 2026-12-03.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "paddy",
    "name": "Paddy",
    "hindiName": "धान",
    "category": "Cereals",
    "aliases": [
      "paddy",
      "rice",
      "paddy dhan common",
      "paddy dhan basmati",
      "dhan",
      "धान",
      "चावल"
    ],
    "imageAlt": "Paddy fields in India",
    "image": "/images/crops/indian-paddy-field.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Paddy_fields_in_India.jpg",
    "credit": "mtkopone (Mikko Koponen)",
    "license": "CC BY 2.0",
    "licenseUrl": "https://creativecommons.org/licenses/by/2.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Existing local WebP; author/license corrected against Commons source on 2026-12-03.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "maize",
    "name": "Maize",
    "hindiName": "मक्का",
    "category": "Cereals",
    "aliases": [
      "maize",
      "corn",
      "makka",
      "मक्का"
    ],
    "imageAlt": "Harvested maize cobs",
    "image": "/images/mandi/crops/maize.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Corn_-_Zea_mays.jpg",
    "credit": "Tomas Castelazo, www.tomascastelazo.com / Wikimedia Commons",
    "license": "CC BY-SA 4.0",
    "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "potato",
    "name": "Potato",
    "hindiName": "आलू",
    "category": "Vegetables",
    "aliases": [
      "potato",
      "potatoes",
      "aloo",
      "आलू"
    ],
    "imageAlt": "A potato tuber",
    "image": "/images/mandi/crops/potato.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Potato_(3780830486).jpg",
    "credit": "ben dalton from leeds, uk",
    "license": "CC BY 2.0",
    "licenseUrl": "https://creativecommons.org/licenses/by/2.0",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "onion",
    "name": "Onion",
    "hindiName": "प्याज",
    "category": "Vegetables",
    "aliases": [
      "onion",
      "onions",
      "pyaz",
      "प्याज"
    ],
    "imageAlt": "An onion bulb",
    "image": "/images/mandi/crops/onion.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Onion_scanned.png",
    "credit": "Χρήστης:Andrikkos",
    "license": "Public domain",
    "licenseUrl": "https://creativecommons.org/publicdomain/mark/1.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "tomato",
    "name": "Tomato",
    "hindiName": "टमाटर",
    "category": "Vegetables",
    "aliases": [
      "tomato",
      "tomatoes",
      "tamatar",
      "टमाटर"
    ],
    "imageAlt": "A ripe tomato",
    "image": "/images/mandi/crops/tomato.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Tomato_(1).jpg",
    "credit": "Renee Comet (Photographer)",
    "license": "Public domain",
    "licenseUrl": "https://creativecommons.org/publicdomain/mark/1.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "mustard",
    "name": "Mustard",
    "hindiName": "सरसों",
    "category": "Oilseeds",
    "aliases": [
      "mustard",
      "mustard seed",
      "sarson",
      "सरसों"
    ],
    "imageAlt": "Mustard seeds",
    "image": "/images/mandi/crops/mustard.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Mustard.png",
    "credit": "Novalis at en.wikipedia",
    "license": "CC BY-SA 3.0",
    "licenseUrl": "http://creativecommons.org/licenses/by-sa/3.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "soybean",
    "name": "Soybean",
    "hindiName": "सोयाबीन",
    "category": "Oilseeds",
    "aliases": [
      "soybean",
      "soyabean",
      "soybeans",
      "सोयाबीन"
    ],
    "imageAlt": "Soybean plants",
    "image": "/images/mandi/crops/soybean.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Soybeans.jpg",
    "credit": "",
    "license": "Public domain",
    "licenseUrl": "https://creativecommons.org/publicdomain/mark/1.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "cotton",
    "name": "Cotton",
    "hindiName": "कपास",
    "category": "Commercial Crops",
    "aliases": [
      "cotton",
      "kapas",
      "कपास"
    ],
    "imageAlt": "A mature cotton boll",
    "image": "/images/mandi/crops/cotton.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Mature_Cotton_Boll.jpg",
    "credit": "Alabama Extension",
    "license": "CC0",
    "licenseUrl": "http://creativecommons.org/publicdomain/zero/1.0/deed.en",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "sugarcane",
    "name": "Sugarcane",
    "hindiName": "गन्ना",
    "category": "Commercial Crops",
    "aliases": [
      "sugarcane",
      "sugar cane",
      "ganna",
      "गन्ना"
    ],
    "imageAlt": "Flowering sugarcane plants",
    "image": "/images/mandi/crops/sugarcane.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Sugarcane_field_(1).jpg",
    "credit": "Scott Bauer, U.S. Department of Agriculture",
    "license": "Public domain",
    "licenseUrl": "https://creativecommons.org/publicdomain/mark/1.0/",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "chana",
    "name": "Chana",
    "hindiName": "चना",
    "category": "Pulses",
    "aliases": [
      "chana",
      "bengal gram gram whole",
      "bengal gram",
      "gram",
      "chickpea",
      "chickpeas",
      "चना"
    ],
    "imageAlt": "Chickpeas shown on a plate",
    "image": "/images/mandi/crops/chana.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Chickpeas.JPG",
    "credit": "Hannahdownes",
    "license": "CC BY-SA 4.0",
    "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "banana",
    "name": "Banana",
    "hindiName": "केला",
    "category": "Fruits",
    "aliases": [
      "banana",
      "bananas",
      "kela",
      "केला"
    ],
    "imageAlt": "Banana fruit",
    "image": "/images/mandi/crops/banana.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Bananas_(white_background).jpg",
    "credit": "Justus Blümer from Deutschland",
    "license": "CC BY 2.0",
    "licenseUrl": "https://creativecommons.org/licenses/by/2.0",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  },
  {
    "id": "turmeric",
    "name": "Turmeric",
    "hindiName": "हल्दी",
    "category": "Spices",
    "aliases": [
      "turmeric",
      "haldi",
      "हल्दी"
    ],
    "imageAlt": "Turmeric rhizomes and powder",
    "image": "/images/mandi/crops/turmeric.webp",
    "sourceUrl": "https://commons.wikimedia.org/wiki/File:Curcuma_longa_roots.jpg",
    "credit": "Simon A. Eugster",
    "license": "CC BY-SA 3.0",
    "licenseUrl": "https://creativecommons.org/licenses/by-sa/3.0",
    "checkedOn": "2026-12-02",
    "modifications": "Resized and converted to WebP; UI may crop to fit.",
    "imageNote": "Crop identification photograph; not a photograph of a particular market lot or variety."
  }
]

export const POPULAR_CROPS = MANDI_CROPS.slice(0, 10)
const normalize = (value: string) => value.toLocaleLowerCase().replace(/[()_/-]+/g, " ").replace(/\s+/g, " ").trim()
/** Exact aliases only; unknown commodities must not inherit an unrelated photograph. */
export function getCropVisual(commodity: string): CropVisual | null {
  const query = normalize(commodity || "")
  return MANDI_CROPS.find(crop => crop.aliases.some(alias => normalize(alias) === query)) ?? null
}
const categoryChoices: [MandiCategory, string, string][] = [
  ["Cereals", "अनाज", "wheat"], ["Pulses", "दालें", "chana"],
  ["Vegetables", "सब्जियाँ", "tomato"], ["Fruits", "फल", "banana"],
  ["Oilseeds", "तिलहन", "mustard"], ["Spices", "मसाले", "turmeric"],
  ["Commercial Crops", "व्यावसायिक फसलें", "cotton"],
]
export const MANDI_CATEGORIES = categoryChoices.map(([name, hindiName, cropId]) => {
  const crop = MANDI_CROPS.find(item => item.id === cropId)!
  return { ...crop, id: name, name, hindiName, representativeCrop: crop.name }
})
