import { CORE_GUIDES } from "./guides-core";
import { AGRONOMY_GUIDES } from "./guides-agronomy";
import type { FeatureGuide } from "./types";

export const FEATURE_GUIDES: FeatureGuide[] = [
  ...CORE_GUIDES,
  ...AGRONOMY_GUIDES,
];
