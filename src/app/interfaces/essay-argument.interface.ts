// Possible categories for an essay argument.
type ArgumentType =
  | 'lead'
  | 'position'
  | 'claim'
  | 'counterclaim'
  | 'rebuttal'
  | 'evidence'
  | 'concluding-statement';

// Possible quality ratings for an argument.
export type Quality = 'ineffective' | 'adequate' | 'effective';

// Data model for a single essay argument.
export interface EssayArgument {
  // Unique ID for this argument 
  id: string;
  // ID of the essay this argument belongs to 
  essayId: string;
  // The argument’s text content 
  content: string;
  // Which category this argument falls into 
  argumentType: ArgumentType;
  // The evaluation rating of the argument 
  quality: Quality;
  // Ordering index for display sequencing 
  order: number;
}
