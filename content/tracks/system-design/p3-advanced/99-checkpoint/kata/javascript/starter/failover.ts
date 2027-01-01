/** What a failover did: who leads now, in which epoch, and how many acknowledged writes were lost. */
export interface Failover {
  readonly partition: number;
  readonly oldLeader: string;
  readonly newLeader: string;
  readonly epoch: number;
  readonly lostWrites: number;
}
