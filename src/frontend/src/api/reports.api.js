import axios from "./axios";

export const getFinalReportsRequest = async () => {
  const res = await axios.get("/reports/final");
  return res.data;
};

export const previewFinalReportRequest = async (filename) => {
  const safeFilename = encodeURIComponent(filename);
  const res = await axios.get(`/reports/final/${safeFilename}/preview`);
  return res.data;
};

export const downloadFinalReportRequest = async (filename) => {
  const safeFilename = encodeURIComponent(filename);
  const res = await axios.get(`/reports/final/${safeFilename}`, {
    responseType: "blob",
  });
  return res.data;
};

export const getOracleTableRequest = async (tableName) => {
  const res = await axios.get(`/oracle/tables/${tableName}`);
  return res.data;
};