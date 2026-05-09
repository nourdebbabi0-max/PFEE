import { useAuth } from "../hooks/useAuth";
import { Link } from "react-router-dom";

export default function HomePage() {
  const { user } = useAuth();

  const isAdmin = user?.departement === "Administration";

  return (
    <div className="content-grid">
      <section className="card dashboard-card">
        <h2>Accueil</h2>
        <p>
          Bienvenue <strong>{user?.nom_complet}</strong>.
        </p>
        <p>Email : {user?.email}</p>
        <p>Département : {user?.departement || "Non défini"}</p>
      </section>

      {isAdmin ? (
        <section className="admin-shortcuts-grid">
          <Link to="/app/admin/utilisateurs" className="admin-shortcut-card">
            <h3>Gérer les utilisateurs</h3>
            <p>Consulter, filtrer, rechercher et administrer les comptes.</p>
          </Link>

          <Link to="/app/powerbi/avances" className="admin-shortcut-card">
            <h3>Consulter les avances</h3>
            <p>Accéder au module des avances.</p>
          </Link>

          <Link to="/app/powerbi/remboursement" className="admin-shortcut-card">
            <h3>Consulter le suivi des remboursements</h3>
            <p>Accéder au module des remboursements.</p>
          </Link>

          <Link to="/app/powerbi/service" className="admin-shortcut-card">
            <h3>Consulter les services</h3>
            <p>Consulter les indicateurs liés aux services.</p>
          </Link>

          <Link to="/app/commercial/parc-sos-data" className="admin-shortcut-card">
            <h3>Parc SOS et DATA</h3>
            <p>Suivre l’évolution du parc SOS et DATA.</p>
          </Link>

          <Link to="/app/analyse/rapports-finaux" className="admin-shortcut-card">
            <h3>Consulter les rapports finaux</h3>
            <p>Accéder aux rapports consolidés.</p>
          </Link>
        </section>
      ) : null}
    </div>
  );
}