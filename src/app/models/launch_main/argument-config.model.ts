export interface ArgumentConfig {
  /**
   * Mapping from an argument type key (e.g. "Claim", "Premise")
   * to its label and color.
   */
  arg_type: Record<string, {
    label: string;
    color: string;
    show: boolean;
  }>;
  /**
   * Mapping from an effectiveness key (e.g. "weak", "strong") to its
   * label, color and a flag indicating whether to show it.
   */
  arg_eff: Record<string, {
    label: string;
    color: string;
    show: boolean;
  }>;
}
