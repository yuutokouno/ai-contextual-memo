export type EdgeStrength = "強い" | "普通" | "弱い";

export function getEdgeStrength(similarity: number): EdgeStrength {
  if (similarity >= 0.8) return "強い";
  if (similarity >= 0.6) return "普通";
  return "弱い";
}

export function getStrengthColor(strength: EdgeStrength): string {
  switch (strength) {
    case "強い":
      return "rgba(199, 210, 254, 0.8)"; // bright indigo
    case "普通":
      return "rgba(129, 140, 248, 0.5)"; // medium indigo
    case "弱い":
      return "rgba(99, 102, 241, 0.25)"; // dim indigo
  }
}

export function getStrengthWidth(strength: EdgeStrength): number {
  switch (strength) {
    case "強い":
      return 2.5;
    case "普通":
      return 1.5;
    case "弱い":
      return 0.8;
  }
}
