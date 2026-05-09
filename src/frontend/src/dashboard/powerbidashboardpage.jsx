import PowerBIFrame from "../components/common/powerbiframe.jsx";
import {
  getPowerBiPageUrl,
  POWERBI_PAGE_NAMES
} from "../utils/powerbiconfig.js";

const PAGE_META = {
  home: {
    title: "Home",
    description: "Accueil du dashboard Power BI.",
    pageName: POWERBI_PAGE_NAMES.home
  },
  avances: {
    title: "Consulter les avances",
    description: "Dashboard des avances.",
    pageName: POWERBI_PAGE_NAMES.avances
  },
  avancesHeure: {
    title: "Consulter le suivi par heure des avances",
    description: "Analyse horaire des avances.",
    pageName: POWERBI_PAGE_NAMES.avancesHeure
  },
  remboursement: {
    title: "Consulter le suivi des remboursements",
    description: "Dashboard des remboursements.",
    pageName: POWERBI_PAGE_NAMES.remboursement
  },
  remboursementHeure: {
    title: "Consulter le suivi par heure des remboursements",
    description: "Analyse horaire des remboursements.",
    pageName: POWERBI_PAGE_NAMES.remboursementHeure
  },
  service: {
    title: "Consulter les services",
    description: "Dashboard des services.",
    pageName: POWERBI_PAGE_NAMES.service
  },
  aideDecision: {
    title: "Aide à la décision",
    description: "Système d’aide à la décision et insights.",
    pageName: POWERBI_PAGE_NAMES.aideDecision
  }
};

export default function PowerBIDashboardPage({ pageKey }) {
  const page = PAGE_META[pageKey] || PAGE_META.home;
  const iframeUrl = getPowerBiPageUrl(page.pageName);

  return (
    <div className="powerbi-page">
      <PowerBIFrame title={page.title} src={iframeUrl} />
    </div>
  );
}