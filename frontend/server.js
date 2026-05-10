/**
 * FlightHub Frontend — Express server
 * Serves the SPA from /public. The UI talks directly to the FastAPI backend.
 */
const express = require("express");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.static(path.join(__dirname, "public")));

app.get("*", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

app.listen(PORT, () => {
  console.log(`✈  FlightHub UI → http://localhost:${PORT}`);
});
