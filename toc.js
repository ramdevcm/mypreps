// Populate the sidebar
//
// This is a script, and not included directly in the page, to control the total size of the book.
// The TOC contains an entry for each page, so if each page includes a copy of the TOC,
// the total size of the page becomes O(n**2).
class MDBookSidebarScrollbox extends HTMLElement {
    constructor() {
        super();
    }
    connectedCallback() {
        this.innerHTML = '<ol class="chapter"><li class="chapter-item expanded affix "><li class="part-title">Overview</li><li class="chapter-item expanded "><a href="overview.html"><strong aria-hidden="true">1.</strong> Introduction</a></li><li class="chapter-item expanded "><a href="contributors.html"><strong aria-hidden="true">2.</strong> Contributors</a></li><li class="chapter-item expanded affix "><li class="part-title">Foundations</li><li class="chapter-item expanded "><a href="os/os.html"><strong aria-hidden="true">3.</strong> Operating Systems</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="os/kernel/kernel.html"><strong aria-hidden="true">3.1.</strong> Kernel</a></li><li class="chapter-item expanded "><a href="os/syscalls/syscalls.html"><strong aria-hidden="true">3.2.</strong> System Calls</a></li><li class="chapter-item expanded "><a href="os/program_process/programprocess.html"><strong aria-hidden="true">3.3.</strong> Program vs Process</a></li><li class="chapter-item expanded "><a href="os/threads/threads.html"><strong aria-hidden="true">3.4.</strong> Threads</a></li></ol></li><li class="chapter-item expanded "><a href="linux/linux.html"><strong aria-hidden="true">4.</strong> Linux</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="linux/booting/booting.html"><strong aria-hidden="true">4.1.</strong> Booting Process</a></li><li class="chapter-item expanded "><a href="linux/networking/networking.html"><strong aria-hidden="true">4.2.</strong> Networking</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="linux/networking/osi/osi.html"><strong aria-hidden="true">4.2.1.</strong> OSI Model</a></li><li class="chapter-item expanded "><a href="linux/networking/dns/dns.html"><strong aria-hidden="true">4.2.2.</strong> DNS</a></li><li class="chapter-item expanded "><a href="linux/networking/udp/udp.html"><strong aria-hidden="true">4.2.3.</strong> UDP</a></li><li class="chapter-item expanded "><a href="linux/networking/tcp/tcp.html"><strong aria-hidden="true">4.2.4.</strong> TCP</a></li><li class="chapter-item expanded "><a href="linux/networking/http/http.html"><strong aria-hidden="true">4.2.5.</strong> HTTP, TLS and HTTPS</a></li><li class="chapter-item expanded "><a href="linux/networking/ip/ip.html"><strong aria-hidden="true">4.2.6.</strong> IPv4 vs IPv6</a></li><li class="chapter-item expanded "><a href="linux/networking/icmp/icmp.html"><strong aria-hidden="true">4.2.7.</strong> ICMP</a></li><li class="chapter-item expanded "><a href="linux/networking/troubleshooting/troubleshooting.html"><strong aria-hidden="true">4.2.8.</strong> Troubleshooting</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="linux/networking/troubleshooting/ping/ping.html"><strong aria-hidden="true">4.2.8.1.</strong> ping</a></li><li class="chapter-item expanded "><a href="linux/networking/troubleshooting/traceroute/traceroute.html"><strong aria-hidden="true">4.2.8.2.</strong> traceroute</a></li></ol></li></ol></li></ol></li><li class="chapter-item expanded "><li class="part-title">Intermediate</li><li class="chapter-item expanded "><a href="sre/sre.html"><strong aria-hidden="true">5.</strong> Site Reliability Engineering</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="sre/tools/tools.html"><strong aria-hidden="true">5.1.</strong> Tools</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="sre/tools/virtualization/virtualization.html"><strong aria-hidden="true">5.1.1.</strong> Virtualization</a></li></ol></li></ol></li><li class="chapter-item expanded "><a href="kubernetes/k8s.html"><strong aria-hidden="true">6.</strong> Kubernetes</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="kubernetes/interviews/architecture.html"><strong aria-hidden="true">6.1.</strong> Architecture</a></li><li class="chapter-item expanded "><a href="kubernetes/interviews/kube-proxy.html"><strong aria-hidden="true">6.2.</strong> Kube-Proxy</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="kubernetes/interviews/service-coms.html"><strong aria-hidden="true">6.2.1.</strong> Service - Service Communication</a></li><li class="chapter-item expanded "><a href="kubernetes/interviews/admission-controllers.html"><strong aria-hidden="true">6.2.2.</strong> Admission Controllers</a></li></ol></li></ol></li><li class="chapter-item expanded "><a href="aws/aws.html"><strong aria-hidden="true">7.</strong> AWS</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="aws/s3/s3.html"><strong aria-hidden="true">7.1.</strong> S3: How Data Is Stored</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="aws/s3/s3-internals.html"><strong aria-hidden="true">7.1.1.</strong> S3 Architecture Deep Dive</a></li><li class="chapter-item expanded "><a href="aws/s3/s3-architect.html"><strong aria-hidden="true">7.1.2.</strong> S3 Architect Takeaways</a></li></ol></li><li class="chapter-item expanded "><a href="aws/aurora/rds-vs-aurora.html"><strong aria-hidden="true">7.2.</strong> RDS vs Aurora</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="aws/aurora/aurora-storage.html"><strong aria-hidden="true">7.2.1.</strong> Aurora Storage Layer</a></li><li class="chapter-item expanded "><a href="aws/aurora/aurora-quorum.html"><strong aria-hidden="true">7.2.2.</strong> Aurora Quorum (6/4/3)</a></li><li class="chapter-item expanded "><a href="aws/aurora/aurora-global.html"><strong aria-hidden="true">7.2.3.</strong> Aurora Global Database</a></li><li class="chapter-item expanded "><a href="aws/aurora/aurora-rto-rpo.html"><strong aria-hidden="true">7.2.4.</strong> Aurora RTO &amp; RPO</a></li></ol></li><li class="chapter-item expanded "><a href="aws/msk/msk.html"><strong aria-hidden="true">7.3.</strong> MSK: Managed Kafka</a></li><li><ol class="section"><li class="chapter-item expanded "><a href="aws/msk/msk-internals.html"><strong aria-hidden="true">7.3.1.</strong> MSK Internals</a></li><li class="chapter-item expanded "><a href="aws/msk/msk-operations.html"><strong aria-hidden="true">7.3.2.</strong> MSK: Operating It Well</a></li></ol></li></ol></li></ol>';
        // Set the current, active page, and reveal it if it's hidden
        let current_page = document.location.href.toString().split("#")[0].split("?")[0];
        if (current_page.endsWith("/")) {
            current_page += "index.html";
        }
        var links = Array.prototype.slice.call(this.querySelectorAll("a"));
        var l = links.length;
        for (var i = 0; i < l; ++i) {
            var link = links[i];
            var href = link.getAttribute("href");
            if (href && !href.startsWith("#") && !/^(?:[a-z+]+:)?\/\//.test(href)) {
                link.href = path_to_root + href;
            }
            // The "index" page is supposed to alias the first chapter in the book.
            if (link.href === current_page || (i === 0 && path_to_root === "" && current_page.endsWith("/index.html"))) {
                link.classList.add("active");
                var parent = link.parentElement;
                if (parent && parent.classList.contains("chapter-item")) {
                    parent.classList.add("expanded");
                }
                while (parent) {
                    if (parent.tagName === "LI" && parent.previousElementSibling) {
                        if (parent.previousElementSibling.classList.contains("chapter-item")) {
                            parent.previousElementSibling.classList.add("expanded");
                        }
                    }
                    parent = parent.parentElement;
                }
            }
        }
        // Track and set sidebar scroll position
        this.addEventListener('click', function(e) {
            if (e.target.tagName === 'A') {
                sessionStorage.setItem('sidebar-scroll', this.scrollTop);
            }
        }, { passive: true });
        var sidebarScrollTop = sessionStorage.getItem('sidebar-scroll');
        sessionStorage.removeItem('sidebar-scroll');
        if (sidebarScrollTop) {
            // preserve sidebar scroll position when navigating via links within sidebar
            this.scrollTop = sidebarScrollTop;
        } else {
            // scroll sidebar to current active section when navigating via "next/previous chapter" buttons
            var activeSection = document.querySelector('#sidebar .active');
            if (activeSection) {
                activeSection.scrollIntoView({ block: 'center' });
            }
        }
        // Toggle buttons
        var sidebarAnchorToggles = document.querySelectorAll('#sidebar a.toggle');
        function toggleSection(ev) {
            ev.currentTarget.parentElement.classList.toggle('expanded');
        }
        Array.from(sidebarAnchorToggles).forEach(function (el) {
            el.addEventListener('click', toggleSection);
        });
    }
}
window.customElements.define("mdbook-sidebar-scrollbox", MDBookSidebarScrollbox);
