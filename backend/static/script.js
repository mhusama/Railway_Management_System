const urlParams = new URLSearchParams(window.location.search);
const trainId = urlParams.get("train_id");
if (trainId) {
  document.getElementById("selectedTrain").value = trainId;
}
