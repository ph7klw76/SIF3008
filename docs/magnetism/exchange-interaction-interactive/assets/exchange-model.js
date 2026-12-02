// Browser formulas are checked against the canonical Python model in lab/.
function pairLevels(exchange) {
  return {
    singlet: 0.75 * exchange,
    triplet: -0.25 * exchange,
  };
}

function magnonEnergy(exchange, spin, phase) {
  return 4 * exchange * spin * Math.sin(phase / 2) ** 2;
}

const exchangeModel = { pairLevels, magnonEnergy };
if (typeof module !== 'undefined') module.exports = exchangeModel;
