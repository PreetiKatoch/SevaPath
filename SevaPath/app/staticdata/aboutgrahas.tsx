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
  /** Western astronomical name shown alongside the graha, e.g. "Shani (Saturn)". */
  englishName: string;
  theme: string;
  shortRemedy: string;
  longRemedy: string;
  icon: any;
  chipColor: string;
  /** "<Planet> is strong when you..." checklist on the Planet Detail screen. */
  checklist: string[];
  checklistHi: string[];
  /** Traditional beej mantra — Sanskrit text is language-invariant, shown in both locales. */
  mantra: { sanskrit: string; transliteration: string };
};

export const GRAHAS: GrahaConfig[] = [
  {
    key: "Surya",
    hindi: "सूर्य",
    englishName: "Sun",
    theme: "Soul • Vitality • Leadership",
    shortRemedy: "Support elders, father figures, those in responsibility.",
    longRemedy:
      "Support the elderly, father figures, or those in positions of responsibility. Offering food, warmth, and essentials to the poor or to institutions that care for the aged is considered beneficial for Surya.",
    icon: require("../../assets/images/grahas/surya.png"),
    chipColor: "#f97316",
    checklist: [
      "Support elderly care homes and senior citizens",
      "Help those in leadership or public responsibility",
      "Donate food, warmth, or daily essentials to the poor",
      "Give with confidence, not reluctance",
    ],
    checklistHi: [
      "वृद्धाश्रमों और वरिष्ठ नागरिकों की सहायता करें",
      "नेतृत्व या सार्वजनिक जिम्मेदारी निभाने वालों की मदद करें",
      "गरीबों को भोजन, गर्मजोशी या दैनिक आवश्यक वस्तुएं दान करें",
      "संकोच नहीं, आत्मविश्वास के साथ दान करें",
    ],
    mantra: { sanskrit: "ॐ सूर्याय नमः", transliteration: "Om Suryaya Namah" },
  },
  {
    key: "Chandra",
    hindi: "चन्द्र",
    englishName: "Moon",
    theme: "Mind • Emotions • Nourishment",
    shortRemedy: "Help mothers, children, and emotional care shelters.",
    longRemedy:
      "Support mothers, children, and those needing emotional or mental care. Donating food, milk, or daily essentials to families and shelters helps balance Chandra.",
    icon: require("../../assets/images/grahas/chandra.png"),
    chipColor: "#3b82f6",
    checklist: [
      "Support mothers, children, and family shelters",
      "Help those needing emotional or mental care",
      "Donate food, milk, or daily nourishment",
      "Offer comfort with patience and warmth",
    ],
    checklistHi: [
      "माताओं, बच्चों और पारिवारिक आश्रयों की सहायता करें",
      "भावनात्मक या मानसिक देखभाल की जरूरत वालों की मदद करें",
      "भोजन, दूध या दैनिक पोषण दान करें",
      "धैर्य और गर्मजोशी के साथ सांत्वना दें",
    ],
    mantra: { sanskrit: "ॐ चन्द्राय नमः", transliteration: "Om Chandraya Namah" },
  },
  {
    key: "Mangal",
    hindi: "मंगल",
    englishName: "Mars",
    theme: "Courage • Energy • Protection",
    shortRemedy: "Support accident victims, emergency and relief work.",
    longRemedy:
      "Help those who protect and serve, or people affected by accidents and conflict. Supporting medical aid, emergency relief, and rehabilitation for the injured is a meaningful remedy for Mangal.",
    icon: require("../../assets/images/grahas/mangal.png"),
    chipColor: "#ef4444",
    checklist: [
      "Support accident and emergency medical aid",
      "Help those who protect and serve others",
      "Contribute to disaster relief and rehabilitation",
      "Act with courage, not aggression",
    ],
    checklistHi: [
      "दुर्घटना और आपातकालीन चिकित्सा सहायता का समर्थन करें",
      "दूसरों की रक्षा और सेवा करने वालों की मदद करें",
      "आपदा राहत और पुनर्वास में योगदान दें",
      "आक्रामकता नहीं, साहस के साथ कार्य करें",
    ],
    mantra: { sanskrit: "ॐ मंगलाय नमः", transliteration: "Om Mangalaya Namah" },
  },
  {
    key: "Budh",
    hindi: "बुध",
    englishName: "Mercury",
    theme: "Intellect • Communication • Skills",
    shortRemedy: "Donate books, sponsor skills and communication aids.",
    longRemedy:
      "Support education, skill-building, and communication aids. Donating books, stationery, or sponsoring vocational training helps strengthen Budh.",
    icon: require("../../assets/images/grahas/budh.png"),
    chipColor: "#22c55e",
    checklist: [
      "Donate books, stationery, or study materials",
      "Sponsor skill-building or vocational training",
      "Support communication aids for students",
      "Share knowledge generously and honestly",
    ],
    checklistHi: [
      "किताबें, स्टेशनरी या अध्ययन सामग्री दान करें",
      "कौशल विकास या व्यावसायिक प्रशिक्षण को प्रायोजित करें",
      "छात्रों के लिए संचार सहायता का समर्थन करें",
      "उदारता और ईमानदारी से ज्ञान साझा करें",
    ],
    mantra: { sanskrit: "ॐ बुधाय नमः", transliteration: "Om Budhaya Namah" },
  },
  {
    key: "Guru",
    hindi: "गुरु",
    englishName: "Jupiter",
    theme: "Wisdom • Teachers • Prosperity",
    shortRemedy: "Fund scholarships, pathshalas, libraries and learning.",
    longRemedy:
      "Support teachers, students, and spiritual seekers. Funding education, scholarships, or maintaining learning spaces like pathshalas, libraries, and gurukuls is a classic remedy for Guru.",
    icon: require("../../assets/images/grahas/guru.png"),
    chipColor: "#eab308",
    checklist: [
      "Fund scholarships and school fees",
      "Support pathshalas, libraries, and gurukuls",
      "Help teachers and spiritual seekers",
      "Give with humility, seeking nothing in return",
    ],
    checklistHi: [
      "छात्रवृत्ति और स्कूल फीस के लिए धन दें",
      "पाठशालाओं, पुस्तकालयों और गुरुकुलों का समर्थन करें",
      "शिक्षकों और आध्यात्मिक साधकों की मदद करें",
      "बदले में कुछ न चाहते हुए विनम्रता से दान करें",
    ],
    mantra: { sanskrit: "ॐ गुरवे नमः", transliteration: "Om Gurave Namah" },
  },
  {
    key: "Shukra",
    hindi: "शुक्र",
    englishName: "Venus",
    theme: "Harmony • Comfort • Relationships",
    shortRemedy: "Give clothes, comfort and dignity to those without.",
    longRemedy:
      "Support those lacking basic comforts and dignity. Donating clothes, personal care items, or helping with housing and marriage-related expenses can pacify Shukra.",
    icon: require("../../assets/images/grahas/shukra.png"),
    chipColor: "#ec4899",
    checklist: [
      "Donate clothes and personal care essentials",
      "Support housing or shelter needs",
      "Help with marriage or family expenses for those in need",
      "Give with warmth, restoring dignity",
    ],
    checklistHi: [
      "कपड़े और व्यक्तिगत देखभाल की आवश्यक वस्तुएं दान करें",
      "आवास या आश्रय की जरूरतों में सहायता करें",
      "जरूरतमंदों के विवाह या पारिवारिक खर्चों में मदद करें",
      "गर्मजोशी के साथ दान दें, गरिमा बहाल करें",
    ],
    mantra: { sanskrit: "ॐ शुक्राय नमः", transliteration: "Om Shukraya Namah" },
  },
  {
    key: "Shani",
    hindi: "शनि",
    englishName: "Saturn",
    theme: "Karma • Discipline • Justice",
    shortRemedy: "Help daily‑wage workers and long‑term care homes.",
    longRemedy:
      "Serve people facing hardship, physical labour, or long-term struggle. Supporting the differently abled, daily wage workers, or long-term care homes is a powerful remedy for Shani.",
    icon: require("../../assets/images/grahas/shani.png"),
    chipColor: "#6366f1",
    checklist: [
      "Help the elderly, poor and needy",
      "Support people with disabilities",
      "Serve animals and laborers",
      "Donate with humility and patience",
    ],
    checklistHi: [
      "बुजुर्गों, गरीबों और जरूरतमंदों की मदद करें",
      "दिव्यांग व्यक्तियों की सहायता करें",
      "पशुओं और श्रमिकों की सेवा करें",
      "विनम्रता और धैर्य के साथ दान करें",
    ],
    mantra: { sanskrit: "ॐ शं शनैश्चराय नमः", transliteration: "Om Sham Shanaishcharaya Namah" },
  },
  {
    key: "Rahu",
    hindi: "राहु",
    englishName: "Rahu",
    theme: "Obsessions • Confusion • Sudden events",
    shortRemedy: "Support de‑addiction, helplines and crisis response.",
    longRemedy:
      "Help those dealing with addiction, social invisibility, or crisis. Donating to de-addiction programs, crisis helplines, or disaster relief aligns with remedies for Rahu.",
    icon: require("../../assets/images/grahas/rahu.png"),
    chipColor: "#0ea5e9",
    checklist: [
      "Support de-addiction and rehabilitation programs",
      "Contribute to crisis helplines",
      "Help disaster and emergency relief efforts",
      "Give steadily, avoiding impulsive excess",
    ],
    checklistHi: [
      "नशामुक्ति और पुनर्वास कार्यक्रमों का समर्थन करें",
      "संकट हेल्पलाइनों में योगदान दें",
      "आपदा और आपातकालीन राहत प्रयासों में मदद करें",
      "आवेगपूर्ण अतिरेक से बचते हुए स्थिर रूप से दान करें",
    ],
    mantra: { sanskrit: "ॐ रां राहवे नमः", transliteration: "Om Raam Rahave Namah" },
  },
  {
    key: "Ketu",
    hindi: "केतु",
    englishName: "Ketu",
    theme: "Detachment • Spirituality • Past karma",
    shortRemedy: "Quietly support ashrams and people on the margins.",
    longRemedy:
      "Support spiritual spaces, meditation centres, and people on the margins. Quiet, anonymous donations to ashrams or to those who cannot repay the favour are linked to Ketu remedies.",
    icon: require("../../assets/images/grahas/ketu.png"),
    chipColor: "#a855f7",
    checklist: [
      "Support ashrams and meditation centres",
      "Help people on the margins of society",
      "Give quietly, without seeking recognition",
      "Choose causes that expect nothing back",
    ],
    checklistHi: [
      "आश्रमों और ध्यान केंद्रों का समर्थन करें",
      "समाज के हाशिए पर रहने वालों की मदद करें",
      "पहचान की चाह के बिना चुपचाप दान करें",
      "ऐसे कारण चुनें जो बदले में कुछ न चाहें",
    ],
    mantra: { sanskrit: "ॐ कें केतवे नमः", transliteration: "Om Kem Ketave Namah" },
  },
];
