/** The metrics of one folder. Do not change it. */
export interface FolderMetrics {
  readonly folder: string;
  readonly afferent: number;
  readonly efferent: number;
  readonly instability: number;
  readonly abstractness: number;
  readonly distance: number;
}
