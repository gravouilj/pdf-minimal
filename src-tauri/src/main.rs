// SPDX-License-Identifier: AGPL-3.0-only
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use std::{io::Write, path::PathBuf, process::{Command, Stdio}};
use serde_json::Value;
use tauri::{Manager, Emitter};
use tauri_plugin_opener::OpenerExt;
mod links;

// Only fixed, reviewed URLs. No document paths or user identifiers.
#[tauri::command]
fn open_project_link(app: tauri::AppHandle, target: String) -> Result<(), String> {
    let url = match target.as_str() {
        "publisher" => links::PUBLISHER_URL,
        "updates" => "https://github.com/gravouilj/pdf-minimal/releases/latest",
        "support" => links::SUPPORT_URL.ok_or("La page de soutien n’est pas encore disponible.")?,
        _ => return Err("Lien non autorisé.".into()),
    };
    app.opener().open_url(url, None::<&str>).map_err(|_| "Impossible d’ouvrir le navigateur.".into())
}


// The target follows the actual native executable, not the WebView user agent.
#[tauri::command]
fn update_target() -> &'static str {
    match (std::env::consts::OS, std::env::consts::ARCH) {
        ("macos", "aarch64") => "macOS-arm64",
        ("macos", "x86_64") => "macOS-x86_64",
        ("windows", "x86_64") => "Windows-x64",
        _ => "",
    }
}
fn update_download_url(tag: &str, target: &str) -> Option<String> {
    let v = tag.strip_prefix('v').unwrap_or(tag);
    let parts: Vec<&str> = v.split('.').collect();
    if parts.len() != 3 || parts.iter().any(|p| p.is_empty() || p.len() > 9 || !p.bytes().all(|b| b.is_ascii_digit()) || (p.len() > 1 && p.starts_with('0'))) { return None; }
    let ext = match target {
        "macOS-arm64" | "macOS-x86_64" => "dmg",
        "Windows-x64" => "exe",
        _ => return None,
    };
    Some(format!("https://github.com/gravouilj/pdf-minimal/releases/download/{tag}/PDF-Minimal-{v}-{target}.{ext}"))
}
#[tauri::command]
fn open_update_download(app: tauri::AppHandle, tag: String) -> Result<(), String> {
    let url = update_download_url(&tag, update_target()).ok_or("Lien non autorisé.")?;
    app.opener().open_url(url, None::<&str>).map_err(|_| "Impossible d’ouvrir le navigateur.".into())
}
#[tauri::command]
fn open_update_release(app: tauri::AppHandle, tag: String) -> Result<(), String> {
    update_download_url(&tag, update_target()).ok_or("Lien non autorisé.")?;
    let url = format!("https://github.com/gravouilj/pdf-minimal/releases/tag/{tag}");
    app.opener().open_url(url, None::<&str>).map_err(|_| "Impossible d’ouvrir le navigateur.".into())
}
#[tauri::command]
fn set_update_menu_language(app: tauri::AppHandle, language: String) {
    #[cfg(target_os = "macos")]
    {
        use tauri::menu::MenuItemKind;
        let label = match language.as_str() {
            "fr" => "Rechercher des mises à jour…",
            "en" => "Check for Updates…",
            "es" => "Buscar actualizaciones…",
            "de" => "Nach Updates suchen…",
            "it" => "Cerca aggiornamenti…",
            "pt" => "Procurar atualizações…",
            "ja" => "アップデートを確認…",
            "zh-Hans" => "检查更新…",
            "zh-Hant" => "檢查更新…",
            "ar" => "التحقق من التحديثات…",
            "hi" => "अपडेट जाँचें…",
            _ => "Check for Updates…",
        };
        if let Some(menu) = app.menu() {
            if let Ok(items) = menu.items() {
                if let Some(MenuItemKind::Submenu(sub)) = items.first() {
                    if let Some(MenuItemKind::MenuItem(item)) = sub.get("check-updates") {
                        let _ = item.set_text(label);
                    }
                }
            }
        }
    }
    #[cfg(not(target_os = "macos"))]
    let _ = (app, language);
}
#[cfg(test)]
mod update_tests {
    use super::*;
    #[test]
    fn only_fixed_release_downloads() {
        assert_eq!(update_download_url("v0.7.0", "macOS-arm64").unwrap(), "https://github.com/gravouilj/pdf-minimal/releases/download/v0.7.0/PDF-Minimal-0.7.0-macOS-arm64.dmg");
        for bad in ["../other","v0.7.0-beta","https://example.com","v00.7.0","1.2","1.2.3/4"] { assert!(update_download_url(bad,"Windows-x64").is_none()); }
        assert!(update_download_url("1.2.3","unknown").is_none());
    }
}

// Production: the bundled worker and Ghostscript are resolved relative to Tauri resources.
#[tauri::command]
async fn pdf_operation(app: tauri::AppHandle, request: Value) -> Result<Value, String> {
    let resources = app.path().resource_dir().map_err(|_| "Ressources locales introuvables.")?;
    tauri::async_runtime::spawn_blocking(move || run_engine(resources, request))
        .await.map_err(|_| "Le moteur a été interrompu.".to_string())?
}
fn run_engine(resources: PathBuf, request: Value) -> Result<Value, String> {
    let op = request.get("op").and_then(Value::as_str).unwrap_or("");
    if !["status","inspect","compress","compress_batch","scan_pdfs","merge","images_to_pdf","pdf_to_images","remove_pages","preview","thumbnails"].contains(&op) {
        return Err("Opération non autorisée.".into());
    }
    let runtime = resources.join("runtime");
    let worker = runtime.join(if cfg!(windows) { "pdf-worker.exe" } else { "pdf-worker" });
    let gs = runtime.join(if cfg!(windows) { "ghostscript/bin/gswin64c.exe" } else { "ghostscript/bin/gs" });
    if !worker.is_file() || !gs.is_file() { return Err("Moteur intégré introuvable. Réinstallez PDF Minimal.".into()); }
    let mut cmd = Command::new(worker);
    cmd.env("PDFMINIMAL_BUNDLED_GS", &gs).env("PDFMINIMAL_GS_ROOT", runtime.join("ghostscript"))
        .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null());
    #[cfg(windows)] { use std::os::windows::process::CommandExt; cmd.creation_flags(0x08000000); }
    let mut child = cmd.spawn().map_err(|_| "Impossible de démarrer le moteur local.".to_string())?;
    let bytes = serde_json::to_vec(&request).map_err(|_| "Requête invalide.".to_string())?;
    if let Some(mut stdin) = child.stdin.take() {
        if stdin.write_all(&bytes).is_err() { let _ = child.kill(); let _ = child.wait(); return Err("Impossible de transmettre la requête locale.".into()); }
    }
    let output = child.wait_with_output().map_err(|_| "Le moteur local ne répond pas.".to_string())?;
    let result: Value = serde_json::from_slice(&output.stdout).map_err(|_| "Réponse invalide du moteur local.".to_string())?;
    if result.get("ok").and_then(Value::as_bool) == Some(true) { Ok(result) } else {
        Err(result.get("error").and_then(Value::as_str).unwrap_or("Échec du traitement local.").to_string())
    }
}
fn main() {
    let builder = tauri::Builder::default().plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init());
    #[cfg(target_os = "macos")]
    let builder = builder.menu(|app| {
        use tauri::menu::{Menu, MenuItem, MenuItemKind};
        let menu = Menu::default(app)?;
        if let Some(MenuItemKind::Submenu(sub)) = menu.items()?.first() {
            let item = MenuItem::with_id(app, "check-updates", "Check for Updates…", true, None::<&str>)?;
            sub.insert(&item, 1)?;
        }
        Ok(menu)
    }).on_menu_event(|app,event| {
        if event.id().as_ref() == "check-updates" {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.show();
                let _ = window.set_focus();
                let _ = window.emit("check-for-updates", ());
            }
        }
    });
    builder.invoke_handler(tauri::generate_handler![pdf_operation, open_project_link, update_target, open_update_download, open_update_release, set_update_menu_language])
        .run(tauri::generate_context!()).expect("Impossible de démarrer PDF Minimal");
}
