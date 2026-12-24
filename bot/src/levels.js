// Level curve: going from level L to L+1 costs 5L² + 50L + 100 XP.
export const cost = (level) => 5 * level * level + 50 * level + 100;

export function progress(xp) {
  let level = 0;
  while (xp >= cost(level)) xp -= cost(level++);
  return { level, into: xp, needed: cost(level) };
}

// XP is shown as a bounty.
export const bounty = (xp) => xp * 10_000;
