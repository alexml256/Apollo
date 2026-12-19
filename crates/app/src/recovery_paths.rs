use std::{
    fs::{self, File},
    path::{Path, PathBuf},
};

/// Returns the per-user data folder for a base directory. The first launch adopts
/// the folder of the previous installation, so libraries and drafts survive the
/// rename. A folder that cannot be moved yet, for example while the previous
/// release is still running, is adopted by a later launch.
pub(crate) fn adopt(base: &Path) -> PathBuf {
    let current = base.join("Apollo");
    if !current.exists() {
        let previous = base.join("Glyph");
        if previous.is_dir() {
            let _ = fs::rename(&previous, &current);
        }
    }
    current
}

pub(crate) fn root() -> Option<PathBuf> {
    if let Some(index) = std::env::var_os("APOLLO_LIBRARY_PATH") {
        return PathBuf::from(index).parent().map(|p| p.join("recovery"));
    }
    dirs::data_local_dir()
        .map(|base| adopt(&base))
        .map(|p| p.join("recovery"))
}

pub(crate) fn pending() -> bool {
    let Some(entries) = root().and_then(|p| fs::read_dir(p).ok()) else {
        return false;
    };
    entries.flatten().any(|e| {
        let p = e.path();
        e.file_name().to_string_lossy().starts_with("draft-")
            && !p.join("closed").is_file()
            && (p.join("a.json").exists() || p.join("b.json").exists())
            && File::options()
                .read(true)
                .write(true)
                .open(p.join("lock"))
                .is_ok_and(|f| f.try_lock().is_ok())
    })
}

#[cfg(test)]
mod tests {
    use super::adopt;

    #[test]
    fn the_first_launch_adopts_the_folder_of_the_previous_release() {
        let base = tempfile::tempdir().unwrap();
        let previous = base.path().join("Glyph");
        std::fs::create_dir(&previous).unwrap();
        std::fs::write(previous.join("library.json"), b"{}").unwrap();
        let current = adopt(base.path());
        assert_eq!(current, base.path().join("Apollo"));
        assert!(current.join("library.json").is_file());
        assert!(!previous.exists());
    }

    #[test]
    fn an_adopted_folder_is_left_alone() {
        let base = tempfile::tempdir().unwrap();
        std::fs::create_dir(base.path().join("Apollo")).unwrap();
        std::fs::create_dir(base.path().join("Glyph")).unwrap();
        assert_eq!(adopt(base.path()), base.path().join("Apollo"));
        assert!(base.path().join("Glyph").is_dir());
    }

    #[test]
    fn a_new_installation_starts_without_a_folder() {
        let base = tempfile::tempdir().unwrap();
        assert_eq!(adopt(base.path()), base.path().join("Apollo"));
        assert!(!base.path().join("Apollo").exists());
    }
}
