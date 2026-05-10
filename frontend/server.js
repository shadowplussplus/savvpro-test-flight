const path = require("path");
const express = require("express");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.static(path.join(__dirname, "public")));

app.listen(PORT, () => {
  console.log(`FlightHub UI at http://localhost:${PORT}`);
  console.log("Ensure the FastAPI backend is running on http://127.0.0.1:8000");
});
