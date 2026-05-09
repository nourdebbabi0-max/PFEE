import { useLocation } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";

function getPageTitle(pathname) {
  const map = {
    "/app": "Accueil",

    "/app/powerbi/home": "Home",
    "/app/powerbi/avances": "Consulter les avances",
    "/app/powerbi/avances-heure": "Consulter le suivi par heure des avances",
    "/app/powerbi/remboursement": "Consulter le suivi des remboursements",
    "/app/powerbi/remboursement-heure": "Consulter le suivi par heure des remboursements",
    "/app/powerbi/service": "Consulter les services",
    "/app/powerbi/aide-decision": "Aide à la décision",

    "/app/commercial/parc-sos-data": "Parc SOS DATA",

    "/app/analyse/elt": "ELT",
    "/app/analyse/rapports-finaux": "Consulter les rapports finaux",

    "/app/admin/utilisateurs": "Gestion des utilisateurs",
    "/app/pfe": "Consulter les résultats du machine learning",
  };

  return map[pathname] || "Dashboard";
}

export default function Topbar() {
  const { user } = useAuth();
  const location = useLocation();

  return (
    <header className="topbar">
      <div>
        <h1 className="topbar-title">{getPageTitle(location.pathname)}</h1>
        <p className="topbar-subtitle">
          Bienvenue, {user?.nom_complet || "Utilisateur"}
        </p>
      </div>
    </header>
  );
}