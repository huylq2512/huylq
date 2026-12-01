// Status text, token dialog and connect button shared by every page that syncs progress.
window.mountSyncUi = (sync, { statusEl, buttonEl, onConnect }) => {
  const STATUS = {
    local: 'Chỉ lưu trên máy này',
    loading: 'Đang tải từ GitHub…',
    pending: 'Chờ lưu…',
    saving: 'Đang lưu lên GitHub…',
    synced: '✓ Đã đồng bộ GitHub',
    error: 'Lỗi đồng bộ',
  };
  sync.onStatus((state, msg) => {
    statusEl.textContent = STATUS[state] + (state === 'error' && msg ? ` (${msg})` : '');
    statusEl.classList.toggle('error', state === 'error');
  });

  const dialog = document.createElement('dialog');
  dialog.innerHTML = `
    <form method="dialog">
      <h3>Đồng bộ tiến độ qua GitHub</h3>
      <p>Tiến độ được lưu thành file JSON (nhánh <code>progress</code>) nên mở trên thiết bị nào cũng thấy.
         Mỗi thiết bị chỉ cần nhập token một lần, dùng chung cho mọi trang.</p>
      <p class="hint">Tạo token tại GitHub → Settings → Developer settings → Fine-grained tokens:
         chỉ chọn repo <b>huylq2512/huylq</b>, quyền <b>Contents: Read and write</b>.</p>
      <input type="password" placeholder="github_pat_…" autocomplete="off">
      <div class="dlg-actions">
        <button data-act="save" value="save">Lưu &amp; đồng bộ</button>
        <button data-act="clear" value="clear" class="danger">Ngắt kết nối</button>
        <button value="close">Đóng</button>
      </div>
    </form>`;
  document.body.append(dialog);
  const input = dialog.querySelector('input');

  buttonEl.onclick = () => { input.value = ''; dialog.showModal(); };
  dialog.querySelector('[data-act=save]').onclick = () => {
    const token = input.value.trim();
    if (!token) return;
    sync.setToken(token);
    onConnect();
  };
  dialog.querySelector('[data-act=clear]').onclick = () => sync.clearToken();
};
