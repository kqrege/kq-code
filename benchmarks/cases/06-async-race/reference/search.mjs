export class SearchState {
    #seq = 0;

    constructor(fetcher) {
        this.fetcher = fetcher;
        this.results = [];
        this.error = null;
        this.busy = false;
    }

    async search(query) {
        const seq = ++this.#seq;
        this.busy = true;
        try {
            const data = await this.fetcher(query);
            if (seq === this.#seq) {
                this.results = data;
                this.error = null;
            }
            return data;
        } catch (err) {
            if (seq === this.#seq) this.error = err;
            throw err;
        } finally {
            if (seq === this.#seq) this.busy = false;
        }
    }
}
