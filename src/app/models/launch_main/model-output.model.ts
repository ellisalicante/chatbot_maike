export interface ModelOutput {
  /** Identifier for each detected argument (co-indexed with the arrays below). */
  arg_id: string[];
  /** Text for each argument */
  arg_text: string[];
  /** Type label per argument. Current values: "Claim", "Premise". */
  arg_type: string[];
  /** Quality label per argument. Current values: "weak", "strong". */
  arg_eff: string[];
  /** Question generated for the student. */
  final_output: string;
  /** Updated model state to persist and resend on future runs. */
  memory: any;
}