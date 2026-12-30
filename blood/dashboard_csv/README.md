# Experimental dashboard_csv

Optional .24 developer CSV structural preflight only, not a replacement for Streamlit/Pandas. Reads explicit bounded 8 MiB stdin, strict UTF-8/no NUL, exact required headers and row structure; returns structure-only count and Pandas-required flag or rc2/no stdout/fixed stderr. Vendor csv files are exact v0.0.24 MIT, notice retained. Existing app and data untouched.

Branch-only Linux/x86_64 QA uses independently copied source, pinned toolchain, compiler known-answer and actual native fixtures. Windows/ARM64 remains separately held. No compiler or runtime binaries committed. No release or deploy job.
