import { useMemo, useState } from "react";
import axios from "axios";
import {
  Activity,
  AlertCircle,
  Database,
  Download,
  ImagePlus,
  Loader2,
  Radar,
  UploadCloud,
} from "lucide-react";


const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [region, setRegion] = useState("unknown");
  const [previewUrl, setPreviewUrl] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const confidenceLabel = useMemo(() => {
    if (!result) {
      return "No scan yet";
    }

    return `${Math.round(result.confidence * 100)}% candidate confidence`;
  }, [result]);

  function handleFileChange(event) {
    const file = event.target.files?.[0];
    setError("");
    setResult(null);
    setSelectedFile(file || null);

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    setPreviewUrl(file ? URL.createObjectURL(file) : "");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (!selectedFile) {
      setError("Choose a Moon image before starting analysis.");
      return;
    }

    const formData = new FormData();
    formData.append("image", selectedFile);
    formData.append("region", region);

    setIsAnalyzing(true);
    setError("");

    try {
      const response = await axios.post(`${API_BASE_URL}/api/analyze/`, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });
      setResult(response.data);
    } catch (requestError) {
      const apiMessage = requestError.response?.data?.error;
      setError(apiMessage || "Analysis failed. Check that the Django server is running.");
    } finally {
      setIsAnalyzing(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <div className="panel upload-panel">
          <div className="brand-row">
            <div className="brand-mark">
              <Radar size={22} aria-hidden="true" />
            </div>
            <div>
              <h1>Lunar Ice Finder</h1>
              <p>Upload a lunar image and mark high-potential shadow candidates.</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="analysis-form">
            <label className="dropzone">
              <input type="file" accept="image/*" onChange={handleFileChange} />
              <UploadCloud size={34} aria-hidden="true" />
              <span>{selectedFile ? selectedFile.name : "Choose Moon image"}</span>
            </label>

            <label className="field-label" htmlFor="region">
              Region hint
            </label>
            <select id="region" value={region} onChange={(event) => setRegion(event.target.value)}>
              <option value="unknown">Unknown</option>
              <option value="north">North polar region</option>
              <option value="south">South polar region</option>
            </select>

            <button type="submit" disabled={isAnalyzing} className="primary-button">
              {isAnalyzing ? <Loader2 className="spin" size={19} /> : <ImagePlus size={19} />}
              {isAnalyzing ? "Analyzing" : "Analyze image"}
            </button>
          </form>

          {error && (
            <div className="error-box" role="alert">
              <AlertCircle size={18} aria-hidden="true" />
              {error}
            </div>
          )}

          <div className="status-strip">
            <Activity size={18} aria-hidden="true" />
            <span>{confidenceLabel}</span>
          </div>
        </div>

        <div className="image-grid">
          <ImagePanel title="Input image" imageUrl={previewUrl} emptyText="No source image selected" />
          <ImagePanel
            title="Annotated output"
            imageUrl={result?.annotated_image_url}
            emptyText="Run analysis to see marked candidates"
            downloadUrl={result?.annotated_image_url}
          />
          <ImagePanel
            title="Ice probability heatmap"
            imageUrl={result?.heatmap_image_url}
            emptyText="Run analysis to see probability heatmap"
            downloadUrl={result?.heatmap_image_url}
          />
        </div>

        <aside className="panel results-panel">
          <h2>Candidate Regions</h2>
          {result?.analysis_id && (
            <div className="analysis-id">
              <Database size={16} aria-hidden="true" />
              <span>Stored analysis #{result.analysis_id}</span>
            </div>
          )}
          {!result?.detected_regions?.length && <p className="empty-copy">Detected regions will appear here.</p>}

          {result?.detected_regions?.map((regionItem, index) => (
            <div className="region-row" key={`${regionItem.x}-${regionItem.y}-${index}`}>
              <div>
                <strong>#{index + 1}</strong>
                <span>{regionItem.reason}</span>
              </div>
              <b>{Math.round(regionItem.score * 100)}%</b>
            </div>
          ))}
        </aside>
      </section>
    </main>
  );
}

function ImagePanel({ title, imageUrl, emptyText, downloadUrl }) {
  return (
    <section className="panel image-panel">
      <div className="panel-title-row">
        <h2>{title}</h2>
        {downloadUrl && (
          <a href={downloadUrl} download className="icon-button" title="Download annotated image">
            <Download size={18} aria-hidden="true" />
          </a>
        )}
      </div>

      {imageUrl ? (
        <img src={imageUrl} alt={title} />
      ) : (
        <div className="empty-image">
          <ImagePlus size={28} aria-hidden="true" />
          <span>{emptyText}</span>
        </div>
      )}
    </section>
  );
}

export default App;
