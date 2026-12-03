# Run after every build, including jekyll serve rebuilds, before publication.
Jekyll::Hooks.register :site, :post_write do |site|
  python = ENV.fetch("SOURCE_PAGES_PYTHON", "python3")
  script = File.join(site.source, "scripts", "build_source_pages.py")
  sources = File.join(site.source, "downloads", "opencode-source")
  success = system(python, script, site.dest, sources, "--baseurl", site.config.fetch("baseurl", "").to_s)
  raise Jekyll::Errors::FatalException, "Source-page generation failed" unless success
end
