// Formatting utilities

export const formatScore = (score) => ${(score * 100).toFixed(1)}%;

export const truncate = (str, len = 100) =>
  str && str.length > len ? ${str.slice(0, len)}... : str;

export const formatTimestamp = (iso) =>
  new Date(iso).toLocaleString();
