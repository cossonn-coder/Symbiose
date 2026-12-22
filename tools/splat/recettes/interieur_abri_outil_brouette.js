// SYMBIOSE — outil « brouette » à sa place dans l'abri, en perspective (sprint BROUETTE ②) : cf. recettes/interieur_outil.js.
'use strict';
module.exports = require('./interieur_outil')('brouette', { nom: 'abri', places: require('./interieur_abri').PLACES });
