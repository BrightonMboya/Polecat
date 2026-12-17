/**
 * Everything the journal pages need to agree on: how a category is spelled
 * for a reader, what order posts come in, and how a date is written.
 *
 * The journal is filed under four fixed categories, in the order the filter
 * chips show them. A post must use one of these slugs; the content schema
 * enforces it.
 */
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { getCollection, type CollectionEntry } from 'astro:content'
import { CATEGORIES } from './categories'

export type Post = CollectionEntry<'blog'>

const CATEGORY_LABELS: Record<string, string> = Object.fromEntries(
    CATEGORIES.map((c) => [c.slug, c.label])
)

export const categoryLabel = (slug: string) =>
    CATEGORY_LABELS[slug] ?? slug.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())

/** Newest first, which is the order every listing on the site uses. */
export async function getPosts(): Promise<Post[]> {
    const posts = await getCollection('blog')
    return posts.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf())
}

/** All four categories in their fixed order, each with its posts attached (possibly none). */
export async function getCategories(posts?: Post[]) {
    const all = posts ?? (await getPosts())
    return CATEGORIES.map(({ slug, label }) => ({
        slug,
        label,
        posts: all.filter((post) => post.data.categories.includes(slug)),
    }))
}

/** The category shown on a card — the first one listed on the post. */
export const primaryCategory = (post: Post) => post.data.categories[0]

const FORMATTER = new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
})

export const formatDate = (date: Date) => FORMATTER.format(date)

/** ISO day, for <time datetime>. */
export const isoDate = (date: Date) => date.toISOString().slice(0, 10)

/** Up to `limit` other posts, preferring ones in the same category. */
export function relatedPosts(post: Post, all: Post[], limit = 3): Post[] {
    const others = all.filter((p) => p.id !== post.id)
    const sameCategory = others.filter((p) =>
        p.data.categories.some((c) => post.data.categories.includes(c))
    )
    return [...sameCategory, ...others.filter((p) => !sameCategory.includes(p))].slice(0, limit)
}

/*
 * Post photographs are 1600px wide, but most places show them far smaller: a
 * home-page thumbnail is 200px, a journal card about 400px. Beside each
 * `<slug>-hero.webp` sit `-hero-600.webp` and `-hero-900.webp`, cut once from
 * the same photograph, so the browser can fetch the size it will draw. A
 * hero without both copies gets no srcset and the 1600px file is used as
 * before, so a new post never points at a missing file.
 */
const HERO_WIDTHS = [600, 900]

export function heroSrcset(src?: string): string | undefined {
    if (!src?.endsWith('-hero.webp')) return undefined
    const base = src.slice(0, -'.webp'.length)
    const copies = HERO_WIDTHS.map((w) => `${base}-${w}.webp`)
    if (!copies.every((path) => existsSync(join(process.cwd(), 'public', path)))) return undefined
    return [...copies.map((path, i) => `${path} ${HERO_WIDTHS[i]}w`), `${src} 1600w`].join(', ')
}
