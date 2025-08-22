/**
 * Represents a parsed argument enriched with styling and visibility info.
 * Shared across any model that use this parsing logic.
 */
export interface ParsedArgument {
  /** Unique identifier combining essay and argument ID */
  id: string;
  /** Identifier of the essay this argument belongs to */
  essayId: string;
  /** The text content of the argument */
  content: string;
  /** The raw argument type as returned by the model */
  argumentType: string;
  /** Color code for the argument type, from config */
  argumentTypeColor: string;
  /** The quality label (e.g., 'ineffective', 'effective') */
  quality: string;
  /** Color code for the quality badge, from config */
  qualityColor: string;
  /** Whether to show the quality badge, based on config.show */
  showQuality: boolean;
  /** Ordering index for display sequencing */
  order: number;
}
