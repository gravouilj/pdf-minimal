fn main() {
    println!("cargo:rerun-if-env-changed=PDFMINIMAL_PYTHON");
    println!("cargo:rerun-if-env-changed=PDFMINIMAL_ENGINE");
    tauri_build::build();
}
