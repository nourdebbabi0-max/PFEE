const commercialMenu = [
  {
    label: "Home",
    path: "/app/powerbi/home",
  },
  {
    label: "Consulter les avances",
    path: "/app/powerbi/avances",
  },
  {
    label: "Consulter le suivi par heure des avances",
    path: "/app/powerbi/avances-heure",
  },
  {
    label: "Consulter le suivi des remboursements",
    path: "/app/powerbi/remboursement",
  },
  {
    label: "Consulter le suivi par heure des remboursements",
    path: "/app/powerbi/remboursement-heure",
  },
  {
    label: "Consulter les services",
    path: "/app/powerbi/service",
  },
  {
    label: "Aide à la décision",
    path: "/app/powerbi/aide-decision",
  },
  {
    label: "Voir l’évolution du parc SOS et DATA",
    path: "/app/commercial/parc-sos-data",
  },
  {
    label: "Consulter les résultats du machine learning",
    path: "/app/pfe",
  },
];

const analyseMenu = [
  {
    label: "Consulter les rapports finaux",
    path: "/app/analyse/rapports-finaux",
  },
];

const adminMenu = [
  {
    label: "Gérer les utilisateurs",
    path: "/app/admin/utilisateurs",
  },
  {
    label: "Home",
    path: "/app/powerbi/home",
  },
  {
    label: "Consulter les avances",
    path: "/app/powerbi/avances",
  },
  {
    label: "Consulter le suivi par heure des avances",
    path: "/app/powerbi/avances-heure",
  },
  {
    label: "Consulter le suivi des remboursements",
    path: "/app/powerbi/remboursement",
  },
  {
    label: "Consulter le suivi par heure des remboursements",
    path: "/app/powerbi/remboursement-heure",
  },
  {
    label: "Consulter les services",
    path: "/app/powerbi/service",
  },
  {
    label: "Aide à la décision",
    path: "/app/powerbi/aide-decision",
  },
  {
    label: "Voir l’évolution du parc SOS et DATA",
    path: "/app/commercial/parc-sos-data",
  },
  {
    label: "Consulter les rapports finaux",
    path: "/app/analyse/rapports-finaux",
  },
  {
    label: "Consulter les résultats du machine learning",
    path: "/app/pfe",
  },
];

export function getMenuByDepartment(departement) {
  const value = (departement || "")
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");

  if (value === "commercial") {
    return commercialMenu;
  }

  if (
    value === "analyse operationnel" ||
    value === "analyse operationnelle"
  ) {
    return analyseMenu;
  }

  if (value === "administration" || value === "admin") {
    return adminMenu;
  }

  return [];
}