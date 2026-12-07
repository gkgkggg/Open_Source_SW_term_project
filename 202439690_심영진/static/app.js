const $ = (id) => document.getElementById(id);
const names = {pencil: "연필 스케치", ink: "펜화", cartoon: "카툰"};
let currentFile = null;
let resultUri = null;
let resultName = "sketch.png";
let busy = false;
let revision = 0;

function showError(message) { $("error").textContent = message; $("error").hidden = false; }
function clearError() { $("error").hidden = true; }
function setBusy(value) {
  busy = value;
  $("canvas").setAttribute("aria-busy", String(value));
  $("convert-button").disabled = value || !currentFile;
  $("convert-button").textContent = value ? "그림을 만드는 중…" : "그림으로 변환";
  $("download-button").disabled = value || !resultUri;
  $("sample-button").disabled = value;
  $("image-input").disabled = value;
}
function markChanged() {
  revision += 1;
  $("strength-value").value = $("strength").value;
  $("texture-value").value = $("texture").value;
  if (resultUri) $("status").textContent = "설정이 바뀌었습니다. ‘그림으로 변환’을 눌러 적용하세요. 저장은 현재 보이는 결과를 사용합니다.";
}
function compare() {
  const value = $("comparison").value;
  $("result").style.clipPath = `inset(0 0 0 ${value}%)`;
  $("divider").style.left = `${value}%`;
  $("comparison-value").value = `${value}%`;
}
function selectFile(file) {
  if (!file) return;
  clearError();
  if (file.size > 20 * 1024 * 1024) { showError("파일이 너무 큽니다. 20MB 이하의 사진을 선택하세요."); return; }
  currentFile = file;
  resultUri = null;
  revision += 1;
  $("file-name").textContent = file.name;
  ["original", "result", "divider"].forEach(id => $(id).hidden = true);
  document.querySelectorAll(".image-label").forEach(el => el.hidden = true);
  $("empty").hidden = false;
  $("empty").textContent = "사진을 준비했습니다. ‘그림으로 변환’을 눌러주세요.";
  $("metadata").textContent = "아직 변환하지 않은 사진";
  $("status").textContent = "사진을 선택했습니다. 원하는 스타일과 강도를 고르세요.";
  $("comparison").disabled = true;
  setBusy(false);
}
async function convert() {
  if (!currentFile || busy) return;
  clearError();
  const style = document.querySelector('input[name="style"]:checked').value;
  const version = revision;
  const body = new FormData();
  body.append("image", currentFile);
  body.append("style", style);
  body.append("strength", $("strength").value);
  body.append("texture", $("texture").value);
  setBusy(true);
  $("status").textContent = "사진을 변환하고 있습니다. 잠시 기다려주세요.";
  try {
    const response = await fetch("/api/transform", {method: "POST", body});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "변환에 실패했습니다. 사진을 다시 선택하세요.");
    $("original").src = data.original;
    $("result").src = data.result;
    $("canvas").style.aspectRatio = `${data.width}/${data.height}`;
    ["original", "result", "divider"].forEach(id => $(id).hidden = false);
    document.querySelectorAll(".image-label").forEach(el => el.hidden = false);
    $("empty").hidden = true;
    resultUri = data.result;
    resultName = `${currentFile.name.replace(/\.[^.]+$/, "")}_${style}.png`;
    $("preview-title").textContent = names[style];
    $("metadata").textContent = `${data.width} × ${data.height}px · 강도 ${data.settings.strength} · 질감 ${data.settings.texture}`;
    $("status").textContent = version === revision ? "변환이 완료됐습니다. 비교하거나 PNG로 저장하세요." : "설정이 바뀌었습니다. 다시 변환하면 새 설정이 적용됩니다.";
    $("comparison").disabled = false;
    compare();
  } catch (error) {
    showError(error.message || "프로그램과 연결되지 않습니다. 실행 상태를 확인하세요.");
    $("status").textContent = resultUri ? "이전 변환 결과가 표시되어 있습니다." : "변환하지 못했습니다. 파일을 확인하고 다시 시도하세요.";
  } finally { setBusy(false); }
}
async function useSample() {
  if (busy) return;
  clearError();
  setBusy(true);
  try {
    const response = await fetch("/sample");
    if (!response.ok) throw new Error("샘플 사진을 읽지 못했습니다. 직접 사진을 선택하세요.");
    const blob = await response.blob();
    setBusy(false);
    selectFile(new File([blob], "ducks.jpg", {type:"image/jpeg"}));
    await convert();
  } catch(error) { showError(error.message); $("status").textContent = "직접 사진을 선택해서 시작할 수 있습니다."; setBusy(false); }
}
$("image-input").addEventListener("change", e => selectFile(e.target.files[0]));
$("convert-button").addEventListener("click", convert);
$("sample-button").addEventListener("click", useSample);
["strength", "texture"].forEach(id => $(id).addEventListener("input", markChanged));
document.querySelectorAll('input[name="style"]').forEach(el => el.addEventListener("change", markChanged));
$("comparison").addEventListener("input", compare);
$("reset-button").addEventListener("click", () => {
  document.querySelector('input[value="pencil"]').checked = true;
  $("strength").value = $("texture").value = 50;
  markChanged();
});
$("download-button").addEventListener("click", () => {
  if (!resultUri || busy) return;
  const link = document.createElement("a");
  link.href = resultUri; link.download = resultName;
  document.body.appendChild(link); link.click(); link.remove();
});
useSample();
