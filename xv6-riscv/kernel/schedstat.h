// System-wide dispatch count and quantum, remaining fields for caller only.
struct schedstat {
  uint64 dispatches;
  uint64 wake_time; // cumulative RUNNABLE delay after sleep, in time CSR units
  uint64 wakes;
  uint64 user_yields;
  uint64 kernel_yields;
  int quantum;
  int used;
};
