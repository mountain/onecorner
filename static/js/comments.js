(() => {
  const thread = document.getElementById("disqus_thread");

  function loadComments() {
    window.disqus_config = function () {
      this.page.url = thread.dataset.url;
      this.page.identifier = thread.dataset.identifier;
    };
    const script = document.createElement("script");
    script.src = "https://onecorner.disqus.com/embed.js";
    script.dataset.timestamp = Date.now();
    document.head.appendChild(script);
  }

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        observer.disconnect();
        loadComments();
      }
    }, { rootMargin: "400px" });
    observer.observe(thread);
  } else {
    loadComments();
  }
})();
