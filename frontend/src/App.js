import { useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import PlagiarismDetector from "@/components/PlagiarismDetector";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<PlagiarismDetector />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;