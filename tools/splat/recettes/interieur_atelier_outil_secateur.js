// SYMBIOSE — outil « secateur » à sa place dans l'atelier, en perspective (sprint INTÉRIEUR ATELIER ③) : cf. recettes/interieur_outil.js.
'use strict';
module.exports = require('./interieur_outil')('secateur', { nom: 'atelier', places: require('./interieur_atelier').PLACES });
