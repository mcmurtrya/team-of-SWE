import React from "react";
import ReactDOM from "react-dom/client";
import { App } from "./App";
import { initUiPreferences } from "./lib/uiPreferences";
import "./styles.css";

initUiPreferences();

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
