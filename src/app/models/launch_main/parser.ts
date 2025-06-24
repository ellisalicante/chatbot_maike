import { ModelOutput } from './model-output';
import { ArgumentConfig } from './argument-config.interface';
import { ParsedArgument } from 'src/app/interfaces/parsed-argument';

/**
 * Converts raw model output into an array of ParsedArgument objects,
 * applying labels, colors, and visibility rules from the config.
 */
export function parseModelOutput(
  output: ModelOutput,
  config: ArgumentConfig,
  essayId: string
): ParsedArgument[] {
  return output.arg_id.map((id, idx) => {
    const typeKey = output.arg_type[idx];
    const effKey = String(output.arg_eff[idx]);
    const typeCfg = config.arg_type[typeKey];
    const effCfg = config.arg_eff[effKey];

    return {
      id: `${essayId}-${id}`,
      essayId,
      content: output.arg_text[idx],
      argumentType: typeKey,
      argumentTypeColor: typeCfg.color,
      quality: effCfg.label.toLowerCase(),
      qualityColor: effCfg.color,
      showQuality: effCfg.show,
      order: idx + 1
    };
  });
}
