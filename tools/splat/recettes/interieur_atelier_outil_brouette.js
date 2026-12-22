// SYMBIOSE — outil « brouette » à sa place dans l'atelier, en perspective (sprint BROUETTE ②) : cf. recettes/interieur_outil.js.
'use strict';
module.exports = require('./interieur_outil')('brouette', { nom: 'atelier', places: require('./interieur_atelier').PLACES });
