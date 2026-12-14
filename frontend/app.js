/**
 * AgroScan — Crop Disease Detection Frontend Application
 * Vanilla JavaScript implementation for file handling, multi-stage API state rendering,
 * browser localStorage history, summary statistics, and PDF report downloads.
 */

document.addEventListener("DOMContentLoaded", () => {
  // --- DOM Element References ---
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("fileInput");
  const dropPrompt = document.getElementById("dropPrompt");
  const previewWrapper = document.getElementById("previewWrapper");
  const imagePreview = document.getElementById("imagePreview");
  const changeImageBtn = document.getElementById("changeImageBtn");

  const sampleHealthyBtn = document.getElementById("sampleHealthyBtn");
  const sampleBlightBtn = document.getElementById("sampleBlightBtn");

  const predictBtn = document.getElementById("predictBtn");
  const resetBtn = document.getElementById("resetBtn");
  const btnSpinner = document.getElementById("btnSpinner");
  const predictBtnText = predictBtn.querySelector(".btn-text");

  const errorAlert = document.getElementById("errorAlert");
  const errorMessage = document.getElementById("errorMessage");

  const systemStatusDot = document.getElementById("systemStatusDot");
  const systemStatusText = document.getElementById("systemStatusText");

  // Summary Stats Strip
  const statTotal = document.getElementById("statTotal");
  const statHealthy = document.getElementById("statHealthy");
  const statDiseased = document.getElementById("statDiseased");
  const statRecent = document.getElementById("statRecent");

  // Results Dashboard Views
  const resultsStatusBadge = document.getElementById("resultsStatusBadge");
  const placeholderView = document.getElementById("placeholderView");
  const loadingView = document.getElementById("loadingView");
  const unsuitableView = document.getElementById("unsuitableView");
  const uncertainView = document.getElementById("uncertainView");
  const diagnosisView = document.getElementById("diagnosisView");

  // Unsuitable / Uncertain Fields
  const unsuitableMessage = document.getElementById("unsuitableMessage");
  const unsuitableReason = document.getElementById("unsuitableReason");
  const uncertainMessage = document.getElementById("uncertainMessage");
  const uncertainReason = document.getElementById("uncertainReason");
  const uncertainAlternativesBody = document.getElementById("uncertainAlternativesBody");

  // Successful Diagnosis Details
  const diagnosisBanner = document.getElementById("diagnosisBanner");
  const resCropName = document.getElementById("resCropName");
  const resDiseaseName = document.getElementById("resDiseaseName");
  const resPathogen = document.getElementById("resPathogen");
  const resConditionStatus = document.getElementById("resConditionStatus");
  const resConfidenceVal = document.getElementById("resConfidenceVal");
  const confidenceBarFill = document.getElementById("confidenceBarFill");
  const resDescription = document.getElementById("resDescription");
  const resSymptomsList = document.getElementById("resSymptomsList");
  const resPrevention = document.getElementById("resPrevention");
  const resTreatment = document.getElementById("resTreatment");
  const resAlternativesBody = document.getElementById("resAlternativesBody");
  const resCautionText = document.getElementById("resCautionText");
  const downloadReportBtn = document.getElementById("downloadReportBtn");

  // History Controls
  const historyEmpty = document.getElementById("historyEmpty");
  const historyList = document.getElementById("historyList");
  const clearHistoryBtn = document.getElementById("clearHistoryBtn");

  // Application State
  let currentFile = null;
  let isAnalyzing = false;
  let lastSuccessfulDiagnosis = null;

  const MAX_FILE_SIZE = 10 * 1024 * 1024;
  const ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/webp", "image/bmp"];
  const HISTORY_STORAGE_KEY = "agroscan_history_v1";
  const MAX_HISTORY_ITEMS = 15;

  // =========================================================================
  // 1. Initial Health Check & History Initialization
  // =========================================================================
  async function checkSystemHealth() {
    try {
      const response = await fetch("/api/health");
      if (!response.ok) throw new Error("Health endpoint degraded");
      const data = await response.json();

      if (data.status === "ready" && data.model_loaded) {
        systemStatusDot.className = "status-indicator online";
        systemStatusText.textContent = `Model Ready (${data.classes_count} Classes)`;
      } else {
        systemStatusDot.className = "status-indicator offline";
        systemStatusText.textContent = "Model Degraded";
      }
    } catch (err) {
      systemStatusDot.className = "status-indicator offline";
      systemStatusText.textContent = "Backend Offline";
      console.warn("Could not reach /api/health:", err);
    }
  }

  checkSystemHealth();
  renderHistoryAndStats();

  // =========================================================================
  // 2. Drag & Drop and File Selection Handlers
  // =========================================================================
  dropZone.addEventListener("click", () => {
    if (!currentFile) {
      fileInput.click();
    }
  });

  changeImageBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    fileInput.click();
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      processSelectedFile(e.target.files[0]);
    }
  });

  ["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.remove("dragover");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    const dt = e.dataTransfer;
    if (dt && dt.files && dt.files.length > 0) {
      processSelectedFile(dt.files[0]);
    }
  });

  // =========================================================================
  // 3. File Processing & Preview
  // =========================================================================
  function processSelectedFile(file) {
    hideError();

    if (!ALLOWED_TYPES.includes(file.type.toLowerCase())) {
      showError(
        "Invalid file format. Please upload a standard image file (JPEG, PNG, WEBP, or BMP)."
      );
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      showError(
        `File is too large (${(file.size / (1024 * 1024)).toFixed(1)} MB). Maximum allowed size is 10 MB.`
      );
      return;
    }

    currentFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
      imagePreview.src = e.target.result;
      dropPrompt.classList.add("hidden");
      previewWrapper.classList.remove("hidden");
      predictBtn.disabled = false;
    };
    reader.onerror = () => {
      showError("Failed to read image file. Please try another image.");
    };
    reader.readAsDataURL(file);
  }

  // =========================================================================
  // 4. Quick Sample Test Buttons
  // =========================================================================
  sampleHealthyBtn.addEventListener("click", () => {
    loadPresetSample("/sample_images/tomato_healthy.jpg", "tomato_healthy.jpg");
  });

  sampleBlightBtn.addEventListener("click", () => {
    loadPresetSample("/sample_images/tomato_early_blight.jpg", "tomato_early_blight.jpg");
  });

  async function loadPresetSample(url, filename) {
    hideError();
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error("Preset sample file not found");
      const blob = await response.blob();
      const file = new File([blob], filename, { type: "image/jpeg" });
      processSelectedFile(file);
    } catch (err) {
      showError(`Unable to load sample preset: ${err.message}`);
    }
  }

  // =========================================================================
  // 5. Predict Button & API Call
  // =========================================================================
  predictBtn.addEventListener("click", async () => {
    if (!currentFile || isAnalyzing) return;

    hideError();
    setLoadingState(true);

    const formData = new FormData();
    formData.append("file", currentFile);

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || `Server error (${response.status})`);
      }

      handleApiResponse(data);
    } catch (err) {
      console.error("Prediction failed:", err);
      lastSuccessfulDiagnosis = null;
      showError(err.message || "Failed to communicate with prediction API.");
      showPlaceholderState();
    } finally {
      setLoadingState(false);
    }
  });

  // =========================================================================
  // 6. Multi-State API Response Handling
  // =========================================================================
  function handleApiResponse(data) {
    if (data.status === "unsuitable") {
      lastSuccessfulDiagnosis = null;
      renderUnsuitableState(data);
      return;
    }

    if (data.status === "uncertain") {
      lastSuccessfulDiagnosis = null;
      renderUncertainState(data);
      return;
    }

    if (data.status === "success") {
      lastSuccessfulDiagnosis = data;
      renderDiagnosis(data);
      savePredictionToHistory(data);
      renderHistoryAndStats();
      return;
    }

    lastSuccessfulDiagnosis = null;
    showError("Unexpected response format returned by the server.");
    showPlaceholderState();
  }

  function hideAllResultViews() {
    placeholderView.classList.add("hidden");
    loadingView.classList.add("hidden");
    unsuitableView.classList.add("hidden");
    uncertainView.classList.add("hidden");
    diagnosisView.classList.add("hidden");
  }

  function renderUnsuitableState(data) {
    hideAllResultViews();
    unsuitableView.classList.remove("hidden");

    resultsStatusBadge.textContent = "Not Suitable";
    resultsStatusBadge.style.color = "var(--status-diseased)";

    unsuitableMessage.textContent =
      data.message ||
      "This image does not appear to contain a suitable plant leaf. Please upload a clear photograph of a single plant leaf.";
    unsuitableReason.textContent =
      data.reason || "Image failed plant-leaf color/structure suitability checks.";

    scrollToResultsOnMobile();
  }

  function renderUncertainState(data) {
    hideAllResultViews();
    uncertainView.classList.remove("hidden");

    resultsStatusBadge.textContent = "Uncertain";
    resultsStatusBadge.style.color = "var(--status-warning)";

    uncertainMessage.textContent =
      data.message ||
      "Unable to make a reliable prediction. Please upload a clearer photograph of the leaf.";
    uncertainReason.textContent =
      data.reason || "The model confidence or top-2 class separation was too low.";

    populateAlternativesTable(uncertainAlternativesBody, data.top_3);
    scrollToResultsOnMobile();
  }

  function renderDiagnosis(data) {
    hideAllResultViews();
    diagnosisView.classList.remove("hidden");

    resultsStatusBadge.textContent = "Diagnosis Complete";
    resultsStatusBadge.style.color = "var(--primary)";

    resCropName.textContent = data.crop || "Crop";
    resDiseaseName.textContent = data.disease_name || data.predicted_class;
    resPathogen.textContent = `Pathological Cause: ${data.pathogen || "Unspecified"}`;

    const status = (data.condition_status || "Unknown").toLowerCase();
    resConditionStatus.textContent = data.condition_status || "Unknown";
    resConditionStatus.className = "condition-badge";

    if (status.includes("healthy")) {
      resConditionStatus.classList.add("status-healthy");
      diagnosisBanner.style.borderLeftColor = "var(--status-healthy)";
    } else if (status.includes("pest") || status.includes("warning")) {
      resConditionStatus.classList.add("status-warning");
      diagnosisBanner.style.borderLeftColor = "var(--status-warning)";
    } else {
      resConditionStatus.classList.add("status-diseased");
      diagnosisBanner.style.borderLeftColor = "var(--status-diseased)";
    }

    const conf = Math.max(0, Math.min(100, data.confidence || 0));
    resConfidenceVal.textContent = `${conf.toFixed(1)}%`;
    confidenceBarFill.style.width = "0%";
    setTimeout(() => {
      confidenceBarFill.style.width = `${conf}%`;
    }, 50);

    if (resCautionText && data.prediction_caution) {
      resCautionText.textContent = data.prediction_caution;
    }

    resDescription.textContent =
      data.description || "No specific pathological summary available.";

    resSymptomsList.innerHTML = "";
    if (Array.isArray(data.symptoms) && data.symptoms.length > 0) {
      data.symptoms.forEach((symptom) => {
        const li = document.createElement("li");
        li.textContent = symptom;
        resSymptomsList.appendChild(li);
      });
    } else {
      const li = document.createElement("li");
      li.textContent = "No observable symptoms recorded.";
      resSymptomsList.appendChild(li);
    }

    resPrevention.textContent =
      data.prevention || "Maintain standard crop rotation and irrigation hygiene.";
    resTreatment.textContent =
      data.treatment || "No chemical intervention indicated.";

    populateAlternativesTable(resAlternativesBody, data.top_3);
    scrollToResultsOnMobile();
  }

  function populateAlternativesTable(tbody, items) {
    tbody.innerHTML = "";
    if (!Array.isArray(items)) return;

    items.forEach((item, index) => {
      const tr = document.createElement("tr");

      const tdRank = document.createElement("td");
      tdRank.innerHTML = `<span class="badge-rank">${index + 1}</span>`;

      const tdLabel = document.createElement("td");
      tdLabel.textContent = item.label;
      if (index === 0) tdLabel.style.fontWeight = "700";

      const tdConf = document.createElement("td");
      tdConf.textContent = `${Number(item.confidence).toFixed(2)}%`;
      tdConf.style.fontWeight = index === 0 ? "700" : "500";

      tr.appendChild(tdRank);
      tr.appendChild(tdLabel);
      tr.appendChild(tdConf);
      tbody.appendChild(tr);
    });
  }

  function scrollToResultsOnMobile() {
    if (window.innerWidth < 880) {
      document.getElementById("resultsCard").scrollIntoView({ behavior: "smooth" });
    }
  }

  // =========================================================================
  // 7. Downloadable PDF Diagnosis Report
  // =========================================================================
  downloadReportBtn.addEventListener("click", async () => {
    if (!lastSuccessfulDiagnosis || lastSuccessfulDiagnosis.status !== "success") {
      return;
    }

    const originalText = downloadReportBtn.innerHTML;
    downloadReportBtn.disabled = true;
    downloadReportBtn.innerHTML = "<span>Generating PDF...</span>";

    try {
      const response = await fetch("/api/report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(lastSuccessfulDiagnosis)
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed to generate PDF report.");
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;

      const disposition = response.headers.get("Content-Disposition") || "";
      const match = disposition.match(/filename="?([^"]+)"?/i);
      a.download = match ? match[1] : "AgroScan_Diagnosis_Report.pdf";

      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      showError(err.message || "Could not download PDF diagnosis report.");
    } finally {
      downloadReportBtn.disabled = false;
      downloadReportBtn.innerHTML = originalText;
    }
  });

  // =========================================================================
  // 8. Prediction History & Dashboard Summary (localStorage)
  // =========================================================================
  function loadHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function savePredictionToHistory(data) {
    if (!data || data.status !== "success") return;

    const history = loadHistory();
    const record = {
      id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
      status: "success",
      filename: data.filename || "uploaded_leaf.jpg",
      timestamp: data.timestamp || new Date().toLocaleString(),
      crop: data.crop,
      disease_name: data.disease_name,
      predicted_class: data.predicted_class,
      condition_status: data.condition_status,
      confidence: data.confidence,
      pathogen: data.pathogen,
      description: data.description,
      symptoms: data.symptoms,
      prevention: data.prevention,
      treatment: data.treatment,
      top_3: data.top_3,
      prediction_caution: data.prediction_caution
    };

    history.unshift(record);
    const trimmed = history.slice(0, MAX_HISTORY_ITEMS);
    try {
      localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(trimmed));
    } catch (err) {
      console.warn("Unable to save prediction history to localStorage:", err);
    }
  }

  function renderHistoryAndStats() {
    const history = loadHistory();
    const total = history.length;
    const healthyCount = history.filter((item) =>
      (item.condition_status || "").toLowerCase().includes("healthy")
    ).length;
    const diseasedCount = total - healthyCount;

    statTotal.textContent = String(total);
    statHealthy.textContent = String(healthyCount);
    statDiseased.textContent = String(diseasedCount);

    if (total > 0) {
      const latest = history[0];
      statRecent.textContent = `${latest.crop}: ${latest.disease_name} (${latest.timestamp})`;
      clearHistoryBtn.disabled = false;
      historyEmpty.classList.add("hidden");
      historyList.classList.remove("hidden");
    } else {
      statRecent.textContent = "No analyses yet";
      clearHistoryBtn.disabled = true;
      historyEmpty.classList.remove("hidden");
      historyList.classList.add("hidden");
    }

    historyList.innerHTML = "";
    history.forEach((item) => {
      const row = document.createElement("div");
      row.className = "history-item";

      const isHealthy = (item.condition_status || "").toLowerCase().includes("healthy");
      const badgeClass = isHealthy ? "status-healthy" : "status-diseased";

      const mainDiv = document.createElement("div");
      mainDiv.className = "history-main";

      const titleRow = document.createElement("div");
      titleRow.className = "history-title-row";

      const diseaseSpan = document.createElement("span");
      diseaseSpan.className = "history-disease";
      diseaseSpan.textContent = `${item.crop} — ${item.disease_name}`;

      const statusBadge = document.createElement("span");
      statusBadge.className = `condition-badge ${badgeClass}`;
      statusBadge.style.fontSize = "0.7rem";
      statusBadge.style.padding = "0.15rem 0.55rem";
      statusBadge.textContent = item.condition_status;

      titleRow.appendChild(diseaseSpan);
      titleRow.appendChild(statusBadge);

      const metaDiv = document.createElement("div");
      metaDiv.className = "history-meta";
      metaDiv.textContent = `${item.filename} • ${item.timestamp}`;

      mainDiv.appendChild(titleRow);
      mainDiv.appendChild(metaDiv);

      const actionsDiv = document.createElement("div");
      actionsDiv.className = "history-actions";

      const confSpan = document.createElement("span");
      confSpan.className = "history-conf";
      confSpan.textContent = `${Number(item.confidence).toFixed(1)}%`;

      const viewBtn = document.createElement("button");
      viewBtn.type = "button";
      viewBtn.className = "btn-history-view";
      viewBtn.textContent = "View Details";
      viewBtn.addEventListener("click", () => {
        lastSuccessfulDiagnosis = item;
        renderDiagnosis(item);
        document.getElementById("resultsCard").scrollIntoView({ behavior: "smooth" });
      });

      actionsDiv.appendChild(confSpan);
      actionsDiv.appendChild(viewBtn);

      row.appendChild(mainDiv);
      row.appendChild(actionsDiv);
      historyList.appendChild(row);
    });
  }

  clearHistoryBtn.addEventListener("click", () => {
    localStorage.removeItem(HISTORY_STORAGE_KEY);
    renderHistoryAndStats();
  });

  // =========================================================================
  // 9. Reset & UI State Helpers
  // =========================================================================
  resetBtn.addEventListener("click", () => {
    resetAll();
  });

  function resetAll() {
    currentFile = null;
    lastSuccessfulDiagnosis = null;
    fileInput.value = "";
    imagePreview.src = "";
    previewWrapper.classList.add("hidden");
    dropPrompt.classList.remove("hidden");
    predictBtn.disabled = true;
    hideError();
    showPlaceholderState();
  }

  function showPlaceholderState() {
    hideAllResultViews();
    placeholderView.classList.remove("hidden");
    resultsStatusBadge.textContent = "Awaiting Input";
    resultsStatusBadge.style.color = "var(--text-secondary)";
    confidenceBarFill.style.width = "0%";
  }

  function setLoadingState(isLoading) {
    isAnalyzing = isLoading;
    predictBtn.disabled = isLoading;
    resetBtn.disabled = isLoading;

    if (isLoading) {
      btnSpinner.classList.remove("hidden");
      predictBtnText.textContent = "Analyzing...";
      hideAllResultViews();
      loadingView.classList.remove("hidden");
      resultsStatusBadge.textContent = "Inferring...";
      resultsStatusBadge.style.color = "var(--primary)";
    } else {
      btnSpinner.classList.add("hidden");
      predictBtnText.textContent = "Analyze Leaf Condition";
    }
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorAlert.classList.remove("hidden");
  }

  function hideError() {
    errorAlert.classList.add("hidden");
    errorMessage.textContent = "";
  }
});
