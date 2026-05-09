export default function PowerBIFrame({ title = "Dashboard Power BI", src }) {
  if (!src) {
    return (
      <section className="powerbi-section">
        <div className="powerbi-empty">Lien Power BI manquant.</div>
      </section>
    );
  }

  return (
    <section className="powerbi-section">
      <div className="powerbi-open-link">
        Si Power BI reste blanc, ouvrez le rapport directement puis reconnectez-vous :
        {" "}
        <a href={src} target="_blank" rel="noreferrer">
          ouvrir dans Power BI
        </a>
      </div>
      <iframe
        key={src}
        title={title}
        src={src}
        className="powerbi-iframe"
        referrerPolicy="no-referrer-when-downgrade"
        allowFullScreen
      />
    </section>
  );
}