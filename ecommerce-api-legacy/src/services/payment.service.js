// Simulated gateway: cards starting with "4" are approved.
const APPROVED_PREFIX = '4';

function authorize(card) {
    return card.startsWith(APPROVED_PREFIX) ? 'PAID' : 'DENIED';
}

module.exports = { authorize };
