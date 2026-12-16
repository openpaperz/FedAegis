x = 10:10:200;
my = [2.26,1.88,1.61,1.41,1.27,1.16,1.07,1.00,0.94,0.90,0.86,0.82,0.79,0.76,0.74,0.73,0.71,0.69,0.67,0.66,0.64];
krum = [1.941, 1.662, 1.454, 1.325, 1.229, 1.128, 1.063, 1.006, 0.9587, 0.9021, 0.8569, 0.8309, 0.7994, 0.7849, 0.761, 0.7355, 0.7278, 0.7053, 0.7008, 0.684];
user = [1.932, 1.656, 1.457, 1.3, 1.196, 1.101, 1.035, 0.9779, 0.9228, 0.878, 0.8429, 0.8146, 0.7892, 0.7676, 0.7429, 0.7166, 0.7125, 0.6925, 0.6833, 0.6644];
avg = [1.931, 1.648, 1.443, 1.293, 1.188, 1.091, 1.027, 0.9724, 0.921, 0.8719, 0.8395, 0.8133, 0.7848, 0.7684, 0.7449, 0.7213, 0.7105, 0.6924, 0.6844, 0.6663];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.5, 1.71]); % Set the axis limits.
yticks(0.6:0.3:1.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/40_nonatt_train_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
