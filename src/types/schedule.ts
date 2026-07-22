export interface Schedule {
  enabled: boolean;
  intervalMinutes: number;
  shuffle: boolean;
  pauseOnBattery: boolean;
  pauseOnFullscreen: boolean;
}
