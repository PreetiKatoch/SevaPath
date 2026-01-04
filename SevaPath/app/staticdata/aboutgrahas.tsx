export type GrahaKey =
  | "Surya"
  | "Chandra"
  | "Mangal"
  | "Budh"
  | "Guru"
  | "Shukra"
  | "Shani"
  | "Rahu"
  | "Ketu";

export type GrahaConfig = {
  key: GrahaKey;
  hindi: string;
  theme: string;
  shortRemedy: string;
  longRemedy: string;
  icon: any;
  chipColor: string;
};

export const GRAHAS: GrahaConfig[] = [
  {
    key: "Surya",
    hindi: "सूर्य",
    theme: "Soul • Vitality • Leadership",
    shortRemedy: "Support elders, father figures, those in responsibility.",
    longRemedy:
      "Support the elderly, father figures, or those in positions of responsibility. Offering food, warmth, and essentials to the poor or to institutions that care for the aged is considered beneficial for Surya.",
    icon: require("../../assets/images/grahas/surya.png"),
    chipColor: "#f97316",
  },
  {
    key: "Chandra",
    hindi: "चन्द्र",
    theme: "Mind • Emotions • Nourishment",
    shortRemedy: "Help mothers, children, and emotional care shelters.",
    longRemedy:
      "Support mothers, children, and those needing emotional or mental care. Donating food, milk, or daily essentials to families and shelters helps balance Chandra.",
    icon: require("../../assets/images/grahas/chandra.png"),
    chipColor: "#3b82f6",
  },
  {
    key: "Mangal",
    hindi: "मंगल",
    theme: "Courage • Energy • Protection",
    shortRemedy: "Support accident victims, emergency and relief work.",
    longRemedy:
      "Help those who protect and serve, or people affected by accidents and conflict. Supporting medical aid, emergency relief, and rehabilitation for the injured is a meaningful remedy for Mangal.",
    icon: require("../../assets/images/grahas/mangal.png"),
    chipColor: "#ef4444",
  },
  {
    key: "Budh",
    hindi: "बुध",
    theme: "Intellect • Communication • Skills",
    shortRemedy: "Donate books, sponsor skills and communication aids.",
    longRemedy:
      "Support education, skill-building, and communication aids. Donating books, stationery, or sponsoring vocational training helps strengthen Budh.",
    icon: require("../../assets/images/grahas/budh.png"),
    chipColor: "#22c55e",
  },
  {
    key: "Guru",
    hindi: "गुरु",
    theme: "Wisdom • Teachers • Prosperity",
    shortRemedy: "Fund scholarships, pathshalas, libraries and learning.",
    longRemedy:
      "Support teachers, students, and spiritual seekers. Funding education, scholarships, or maintaining learning spaces like pathshalas, libraries, and gurukuls is a classic remedy for Guru.",
    icon: require("../../assets/images/grahas/guru.png"),
    chipColor: "#eab308",
  },
  {
    key: "Shukra",
    hindi: "शुक्र",
    theme: "Harmony • Comfort • Relationships",
    shortRemedy: "Give clothes, comfort and dignity to those without.",
    longRemedy:
      "Support those lacking basic comforts and dignity. Donating clothes, personal care items, or helping with housing and marriage-related expenses can pacify Shukra.",
    icon: require("../../assets/images/grahas/shukra.png"),
    chipColor: "#ec4899",
  },
  {
    key: "Shani",
    hindi: "शनि",
    theme: "Karma • Discipline • Justice",
    shortRemedy: "Help daily‑wage workers and long‑term care homes.",
    longRemedy:
      "Serve people facing hardship, physical labour, or long-term struggle. Supporting the differently abled, daily wage workers, or long-term care homes is a powerful remedy for Shani.",
    icon: require("../../assets/images/grahas/shani.png"),
    chipColor: "#6366f1",
  },
  {
    key: "Rahu",
    hindi: "राहु",
    theme: "Obsessions • Confusion • Sudden events",
    shortRemedy: "Support de‑addiction, helplines and crisis response.",
    longRemedy:
      "Help those dealing with addiction, social invisibility, or crisis. Donating to de-addiction programs, crisis helplines, or disaster relief aligns with remedies for Rahu.",
    icon: require("../../assets/images/grahas/rahu.png"),
    chipColor: "#0ea5e9",
  },
  {
    key: "Ketu",
    hindi: "केतु",
    theme: "Detachment • Spirituality • Past karma",
    shortRemedy: "Quietly support ashrams and people on the margins.",
    longRemedy:
      "Support spiritual spaces, meditation centres, and people on the margins. Quiet, anonymous donations to ashrams or to those who cannot repay the favour are linked to Ketu remedies.",
    icon: require("../../assets/images/grahas/ketu.png"),
    chipColor: "#a855f7",
  },
];
