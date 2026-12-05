export type Phase = "lobby" | "choose_trump" | "play" | "round_end" | "match_end";

export interface PlayerInfo {
  seat: number;
  name: string;
  card_count: number;
}

export interface TrickPlay {
  seat: number;
  card: string;
}

export interface RoemEntry {
  seat: number;
  kind: string;
  points: number;
}

export interface GameState {
  phase: Phase;
  round: number;
  dealer: number;
  trump: string | null;
  trump_chooser: number | null;
  turn: number | null;
  you: number;
  hand: string[];
  players: PlayerInfo[];
  trick: TrickPlay[];
  last_trick: TrickPlay[];
  round_points: number[];
  round_roem: RoemEntry[];
  scores: number[];
  target: number;
  teams: number[][];
  winner: number | null;
}

export const SUIT_SYMBOLS: Record<string, string> = {
  C: "\u2663",
  D: "\u2666",
  H: "\u2665",
  S: "\u2660",
};

export const SUIT_NAMES: Record<string, string> = {
  C: "clubs",
  D: "diamonds",
  H: "hearts",
  S: "spades",
};

export function cardLabel(card: string): string {
  return `${card.slice(0, -1)}${SUIT_SYMBOLS[card.slice(-1)] ?? ""}`;
}

export function isRed(card: string): boolean {
  return card.endsWith("H") || card.endsWith("D");
}
