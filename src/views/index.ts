export function renderHomePage(): string {
  // Use a different delimiter or escape backticks carefully
  return `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kale Dictionary | Kalenjin-English</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://unpkg.com/lucide@latest"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        border: "hsl(240 5.9% 90%)",
                        input: "hsl(240 5.9% 90%)",
                        ring: "hsl(240 5.9% 10%)",
                        background: "hsl(0 0% 100%)",
                        foreground: "hsl(240 10% 3.9%)",
                        primary: {
                            DEFAULT: "hsl(240 5.9% 10%)",
                            foreground: "hsl(0 0% 98%)",
                        },
                        secondary: {
                            DEFAULT: "hsl(240 4.8% 95.9%)",
                            foreground: "hsl(240 5.9% 10%)",
                        },
                        muted: {
                            DEFAULT: "hsl(240 4.8% 95.9%)",
                            foreground: "hsl(240 3.8% 46.1%)",
                        },
                        card: {
                            DEFAULT: "hsl(0 0% 100%)",
                            foreground: "hsl(240 10% 3.9%)",
                        },
                    },
                    borderRadius: {
                        lg: "0.5rem",
                        md: "calc(0.5rem - 2px)",
                        sm: "calc(0.5rem - 4px)",
                    },
                    fontFamily: {
                        sans: ["Inter", "sans-serif"],
                    },
                }
            }
        }
    </script>
    <style>
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-background text-foreground min-h-screen flex flex-col">
    <header class="border-b sticky top-0 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 z-50">
        <div class="container mx-auto px-4 py-3 flex items-center justify-between">
            <div class="flex items-center gap-2">
                <i data-lucide="book-marked" class="w-6 h-6 text-primary"></i>
                <h1 class="text-xl font-bold tracking-tight">Kale Dictionary</h1>
            </div>
            <nav class="hidden md:flex items-center gap-6 text-sm font-medium">
                <a href="/api/metadata" class="text-muted-foreground hover:text-foreground">Metadata</a>
                <a href="/api/topics" class="text-muted-foreground hover:text-foreground">Topics</a>
                <a href="/api/dialects" class="text-muted-foreground hover:text-foreground">Dialects</a>
            </nav>
        </div>
    </header>

    <main class="flex-1 container mx-auto px-4 py-12 max-w-4xl">
        <div class="text-center mb-12">
            <h2 class="text-4xl font-extrabold tracking-tight mb-4 text-primary">Discover Kalenjin Language</h2>
            <p class="text-muted-foreground text-lg">Search through thousands of words, translations, and dialects.</p>
        </div>

        <div class="relative group max-w-2xl mx-auto mb-12">
            <i data-lucide="search" class="absolute left-4 top-4 w-5 h-5 text-muted-foreground group-focus-within:text-primary transition-colors"></i>
            <input 
                type="text" 
                id="search-input" 
                placeholder="Search for a word (e.g. 'cham', 'love', 'karigo')..." 
                class="w-full pl-12 pr-4 py-4 bg-background border-2 rounded-xl focus:outline-none focus:ring-2 focus:ring-ring focus:border-primary transition-all text-lg shadow-sm"
                onkeyup="handleSearch(event)"
            >
            <div id="loading" class="absolute right-4 top-4 hidden">
                <i data-lucide="loader-2" class="w-5 h-5 animate-spin"></i>
            </div>
        </div>

        <div id="results" class="grid gap-4">
            <div class="text-center py-20 text-muted-foreground" id="placeholder">
                <i data-lucide="languages" class="w-12 h-12 mx-auto mb-4 opacity-20"></i>
                <p>Start typing to search the dictionary</p>
            </div>
        </div>
    </main>

    <footer class="border-t py-8 bg-muted/50 mt-auto">
        <div class="container mx-auto px-4 text-center text-sm text-muted-foreground">
            <p>&copy; 2026 Kale Dictionary API. Built with Bun & TypeScript.</p>
        </div>
    </footer>

    <script>
        lucide.createIcons();

        let debounceTimer;
        const resultsEl = document.getElementById('results');
        const loadingEl = document.getElementById('loading');
        const placeholderEl = document.getElementById('placeholder');

        async function handleSearch(e) {
            const query = e.target.value.trim();
            
            if (query.length < 2) {
                if (query.length === 0) {
                    resultsEl.innerHTML = '';
                    resultsEl.appendChild(placeholderEl);
                }
                return;
            }

            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => performSearch(query), 300);
        }

        async function performSearch(query) {
            loadingEl.classList.remove('hidden');
            try {
                const res = await fetch('/api/search?q=' + encodeURIComponent(query));
                const data = await res.json();
                renderResults(data.data || []);
            } catch (err) {
                console.error('Search failed', err);
            } finally {
                loadingEl.classList.add('hidden');
            }
        }

        function renderResults(words) {
            if (!words || words.length === 0) {
                resultsEl.innerHTML = '<div class="bg-card border rounded-lg p-12 text-center text-muted-foreground"><p class="text-lg">No words found for that search.</p><p class="text-sm mt-2">Try a different term or dialect.</p></div>';
                return;
            }

            let html = '';
            words.forEach(word => {
                html += '<div class="bg-card border rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow group animate-in fade-in slide-in-from-bottom-2 duration-300">';
                html += '  <div class="flex items-start justify-between">';
                html += '    <div>';
                html += '      <h3 class="text-2xl font-bold text-primary group-hover:underline cursor-pointer tracking-tight">' + word.kln + '</h3>';
                html += '      <p class="text-lg text-muted-foreground mt-1">' + (word.eng || 'No definition available') + '</p>';
                html += '    </div>';
                html += '    <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-secondary text-secondary-foreground border">' + (word.dialect || 'Standard') + '</span>';
                html += '  </div>';
                
                if (word.examples && word.examples.length > 0) {
                    html += '  <div class="mt-4 p-3 bg-muted/30 rounded-md border-l-4 border-muted">';
                    html += '    <p class="text-sm italic font-medium">\\"' + word.examples[0].kln + '\\"</p>';
                    html += '    <p class="text-xs text-muted-foreground mt-1">' + word.examples[0].eng + '</p>';
                    html += '  </div>';
                }

                html += '  <div class="mt-4 flex flex-wrap gap-2">';
                if (word.topics) {
                    word.topics.forEach(t => {
                        html += '    <span class="inline-flex items-center rounded-md bg-muted px-2 py-1 text-xs font-medium text-muted-foreground ring-1 ring-inset ring-gray-500/10">#' + t + '</span>';
                    });
                }
                html += '  </div>';
                html += '</div>';
            });
            
            resultsEl.innerHTML = html;
            lucide.createIcons();
        }
    </script>
</body>
</html>
`;
}
