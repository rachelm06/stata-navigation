import { useState } from "react";
import "./App.css";

function App() {
  const [image, setImage] = useState(null);
  const [destination, setDestination] = useState("");
  const [instructions, setInstructions] = useState("");

  const handleImageUpload = (e) => {
    const file = e.target.files[0];
    setImage(file);
  };

  const handleNavigate = async () => {
    // 🚧 TODO: Replace this with actual backend / model call
    console.log("Image:", image);
    console.log("Destination:", destination);

    // Placeholder behavior
    setInstructions("Generating navigation instructions...");
    
    // Simulate async call
    setTimeout(() => {
      setInstructions("→ Walk forward\n→ Turn left\n→ Destination reached");
    }, 1500);
  };

  return (
    <div className="container">
      <h1>Stata Navigation</h1>

      {/* Image Upload */}
      <div className="section">
        <label>Upload Image:</label>
        <input type="file" accept="image/*" onChange={handleImageUpload} />
      </div>

      {/* Destination Selector */}
      <div className="section">
        <label>Select Destination:</label>
        <select
          value={destination}
          onChange={(e) => setDestination(e.target.value)}
        >
          <option value="">-- Choose --</option>
          <option value="forbes">Forbes Family Cafe</option>
          <option value="32-123">Classroom 32-123</option>
          <option value="stata-center">Main Entrance</option>
        </select>
      </div>

      {/* Navigate Button */}
      <button onClick={handleNavigate} disabled={!image || !destination}>
        Navigate
      </button>

      {/* Output */}
      {instructions && (
        <div className="output">
          <h3>Instructions:</h3>
          <pre>{instructions}</pre>
        </div>
      )}
    </div>
  );
}

export default App;