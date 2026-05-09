import PowerBIFrame from "../components/common/powerbiframe.jsx";

export default function CommercialParcSosDataPage() {
  const powerBiUrl =
    "https://app.powerbi.com/reportEmbed?reportId=195c2b72-b798-43aa-9c0a-d57eb0a15070&autoAuth=true&ctid=604f1a96-cbe8-43f8-abbf-f8eaf5d85730&filterPaneEnabled=false&navContentPaneEnabled=false&toolbarEnabled=false&pfeEmbedVersion=2";

  return (
    <div className="powerbi-page">
      <PowerBIFrame title="Parc SOS et DATA" src={powerBiUrl} />
    </div>
  );
}